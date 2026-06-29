import os
import sys
import platform
from openrouter import OpenRouterAgent, ToolException
import external.easyeda2kicad as e2k
from external.e2k_helpers import e2k_download_3d_model, e2k_add_footprint_to_lib, e2k_add_symbol_to_lib
import json
from pathlib import Path
import urllib.request
import gzip
import functools
import textwrap
import argparse

external_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "external"))
sys.path.insert(0, external_dir)

if platform.system() == "Windows":
    import external.pyreadline3 as readline
else:
    import readline

OPENROUTER_API_KEY = os.environ["OPENROUTER_API_KEY"]
OPENROUTER_MODEL = os.environ["OPENROUTER_MODEL"]

def post_request(url, data):
    req = urllib.request.Request(
        url=url,
        data=json.dumps(data).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json"
        },
        method="POST"
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode("utf-8"))

@functools.cache
def get_jlcpcb_part_categories_with_subcategories():
    data = post_request(
        "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList/v2",
        data={
            "searchType": 1,
            "pageSize": 0,
        }
    )
    ret = {}
    categories = data["data"]["sortAndCountVoList"]
    for ctg in categories:
        ctg_name = ctg["sortName"]
        ret[ctg_name] = [
            {
                "name": sctg["sortName"],
                "id": sctg["componentSortKeyId"],
            }
            for sctg in ctg["childSortList"]
        ]
    return ret

def get_jlcpcb_part_categories():
    categories = get_jlcpcb_part_categories_with_subcategories()
    return list(categories.keys())

# TODO: return one example of description so its easier to the model to make up the search keywords
def get_jlcpcb_part_subcategories(category):
    categories = get_jlcpcb_part_categories_with_subcategories()
    if category not in categories:
        raise ToolException("Invalid category name.")
    subcategories = categories[category]
    return [sctg["name"] for sctg in subcategories]

# TODO: add support for parameters that have ranges
@functools.cache
def get_jlcpcb_subcategory_parameter_names_and_values(subcategory):
    categories = get_jlcpcb_part_categories_with_subcategories()
    name_id = {}
    for subcategories in categories.values():
        for sctg in subcategories:
            name = sctg["name"]
            assert name_id.get(name) == None
            name_id[name] = sctg["id"]
    if subcategory not in name_id:
        raise ToolException("Invalid subcategory name.")
    subcategory_id = name_id[subcategory]
    data = post_request(
        "https://jlcpcb.com/api/overseas-pcb-order/v1/componentSearch/filterComponentAttribute",
        data={
            "baseQueryDto": {"componentTypeIdList": [subcategory_id]},
        }
    )
    ret = {}
    params = data["data"]["paramList"]
    for param in params:
        name = param["key"]
        ret[name] = [sub["key"] for sub in param["subAggs"]]
    return ret

def get_jlcpcb_subcategory_parameter_names(subcategory):
    params = get_jlcpcb_subcategory_parameter_names_and_values(subcategory)
    return list(params.keys())

def get_jlcpcb_subcategory_parameter_values(subcategory, parameter):
    params = get_jlcpcb_subcategory_parameter_names_and_values(subcategory)
    if parameter not in params:
        raise ToolException("Invalid parameter name.")
    return params[parameter]

def search_jlcpcb_parts(keywords=None, subcategory=None, parameters=[], sort_by_stock_desc=False, page=1):
    data = post_request(
        "https://jlcpcb.com/api/overseas-pcb-order/v1/shoppingCart/smtGood/selectSmtComponentList/v2",
        data={
            "currentPage": page,
            "secondSortName": subcategory,
            "keyword": keywords,
            "componentAttributeList": parameters,
            "sortMode": "STOCK_SORT" if sort_by_stock_desc else None,
            "sortASC": "DESC" if sort_by_stock_desc else None,
            "pageSize": 25,
            "searchType": 3,
            "presaleType": "stock",
            "searchSource": "search",
        }
    )
    data = data["data"]
    if not data:
        raise ToolException("Invalid tool arguments.")
    parts = data["componentPageInfo"]["list"] or []
    return [{
        "name": part["componentName"],
        "desc": part["describe"],
        "code": part["componentCode"],
        "stock": part["stockCount"],
        "price": f'${part["initialPrice"]}',
    } for part in parts]

# TODO: for some parts with valid code this function cannot find specs
def get_jlcpcb_part_specifications(code):
    req = urllib.request.Request(
        url="https://pro.easyeda.com/api/devices/searchByCodes",
        data=f"codes[]={code}".encode("utf-8"),
        headers={
            "Accept-Encoding": "gzip, deflate",
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
            "User-Agent": "easyeda2kicad v0.8.0",
        },
        method="POST"
    )
    with urllib.request.urlopen(req) as resp:
        raw_data = resp.read()
        if "gzip" in resp.headers.get("Content-Encoding", "").lower():
            data = gzip.decompress(raw_data).decode("utf-8")
        else:
            data = raw_data.decode("utf-8")
    result = json.loads(data)["result"]
    if not result:
        raise ToolException("Specifications not found.")
    assert len(result) == 1
    return result[0]["attributes"]

def import_jlcpcb_part_libs_into_kicad_project(code, kicad_project_file, symbols_lib=None, footprints_lib=None):
    kicad_project_file = Path(kicad_project_file)
    if not kicad_project_file.is_file() or not kicad_project_file.name.endswith(".kicad_pro"):
        raise ToolException("Invalid KiCAD project file.")

    api = e2k.EasyedaApi()
    cad_data = api.get_cad_data_of_component(lcsc_id=code)
    if not cad_data:
        raise ToolException("Part STEP model not found.")

    if footprints_lib:
        footprints_lib = kicad_project_file.parent / Path(footprints_lib)
        if not footprints_lib.is_dir() or not footprints_lib.name.endswith(".pretty"):
            raise ToolException("Invalid KiCAD footprints library folder.")
        model_3d_path = e2k_download_3d_model(lib_path=footprints_lib, cad_data=cad_data)
        model_3d_path = Path("${KIPRJMOD}") / model_3d_path.relative_to(kicad_project_file.parent)
        model_3d_path = model_3d_path.as_posix()
        e2k_add_footprint_to_lib(lib_path=footprints_lib, cad_data=cad_data, model_3d_path=model_3d_path)

    if symbols_lib:
        symbols_lib = kicad_project_file.parent / Path(symbols_lib)
        if not symbols_lib.is_file() or not symbols_lib.name.endswith(".kicad_sym"):
            raise ToolException("Invalid KiCAD symbols library file.")
        footprints_lib_name = footprints_lib.name.rsplit(".pretty")[0] if footprints_lib else None
        e2k_add_symbol_to_lib(lib_path=symbols_lib, cad_data=cad_data, footprint_lib_path=footprints_lib_name)

    output = "Added "
    if symbols_lib:
        output += "symbol"
    if symbols_lib and footprints_lib:
        output += " and "
    if footprints_lib:
        output += "footprint with 3D model"
    output += "."
    return output

TOOLS = {
    "get_jlcpcb_part_categories": {
        "function": get_jlcpcb_part_categories,
        "schema": {
            "type": "function",
            "function": {
                "name": "get_jlcpcb_part_categories",
                "description": "Get JLCPCB part categories",
                "parameters": {
                    "type": "object",
                    "properties": {
                    },
                    "required": []
                }
            }
        }
    },
    "get_jlcpcb_part_subcategories": {
        "function": get_jlcpcb_part_subcategories,
        "schema": {
            "type": "function",
            "function": {
                "name": "get_jlcpcb_part_subcategories",
                "description": "Get JLCPCB part subcategories for a given category",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "category": {"type": "string", "description": "Category name"},
                    },
                    "required": ["category"]
                }
            }
        }
    },
    "get_jlcpcb_subcategory_parameter_names": {
        "function": get_jlcpcb_subcategory_parameter_names,
        "schema": {
            "type": "function",
            "function": {
                "name": "get_jlcpcb_subcategory_parameter_names",
                "description": "Get JLCPCB subcategory parameter names",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "subcategory": {"type": "string", "description": "Subcategory name"},
                    },
                    "required": ["subcategory"]
                }
            }
        }
    },
    "get_jlcpcb_subcategory_parameter_values": {
        "function": get_jlcpcb_subcategory_parameter_values,
        "schema": {
            "type": "function",
            "function": {
                "name": "get_jlcpcb_subcategory_parameter_values",
                "description": "Get JLCPCB subcategory parameter values",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "subcategory": {"type": "string", "description": "Subcategory name"},
                        "parameter": {"type": "string", "description": "Parameter name"},
                    },
                    "required": ["subcategory", "parameter"]
                }
            }
        }
    },
    "search_jlcpcb_parts": {
        "function": search_jlcpcb_parts,
        "schema": {
            "type": "function",
            "function": {
                "name": "search_jlcpcb_parts",
                "description": "Search JLCPCB for electronic parts",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "keywords": {"type": "string", "description": "Search keywords"},
                        "subcategory": {"type": "string", "description": "Subcategory name"},
                        "parameters": {"type": "array", "description": "List of objects in format {<param_name>: [<param_value_1>, <param_value_2>, ...]}"},
                        "sort_by_stock_desc": {"type": "boolean", "description": "Sort results by stock descending."},
                        "page": {"type": "integer", "description": "Current results page"},
                    },
                    "required": []
                }
            }
        }
    },
    "get_jlcpcb_part_specifications": {
        "function": get_jlcpcb_part_specifications,
        "schema": {
            "type": "function",
            "function": {
                "name": "get_jlcpcb_part_specifications",
                "description": "Get JLCPCB part specifications",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "code": {"type": "string", "description": "JLCPCB Part code"},
                    },
                    "required": ["code"]
                }
            }
        }
    },
    "import_jlcpcb_part_libs_into_kicad_project": {
        "function": import_jlcpcb_part_libs_into_kicad_project,
        "schema": {
            "type": "function",
            "function": {
                "name": "import_jlcpcb_part_libs_into_kicad_project",
                "description": "Import JLCPCB part symbol, and/or footprint libraries into KiCAD project",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "code": {"type": "string", "description": "JLCPCB Part code"},
                        "kicad_project_file": {"type": "string", "description": "KiCAD project file path (absolute)"},
                        "symbols_lib": {"type": "string", "description": "KiCAD symbols library path (absolute or relative to project path)"},
                        "footprints_lib": {"type": "string", "description": "KiCAD footprints library path (absolute or relative to project path)"},
                    },
                    "required": ["code", "kicad_project_file"]
                }
            }
        }
    },
}

def pprint(chunk):
    BRIGHT_CYAN = "\033[96m"
    DARK_GREEN = "\033[2m\033[32m"
    BRIGHT_GREEN = "\033[92m"
    DARK_RED = "\033[2m\033[31m"
    GRAY = "\033[90m"
    RESET = "\033[0m"

    if chunk["type"] == "final":
        print(f'{BRIGHT_CYAN}{chunk["content"]}{RESET}', end="", flush=True)
    elif chunk["type"] == "tool_call":
        print(f'{BRIGHT_GREEN}{chunk["name"]}({chunk["arguments"]}){RESET}', end="", flush=True)
    elif chunk["type"] == "tool_result":
        items = chunk["result"]
        items_len = len(items)
        if chunk["name"] in ["search_jlcpcb_parts", "get_jlcpcb_subcategory_parameters"]:
            lines = [f"{i:2d}: {item}" for i, item in enumerate(items[:3], 1)]
            if items_len > 3:
                lines.append("[...]")
                lines.append(f"{items_len}: {items[-1]}")
            output = "\n".join(lines) if lines else "0: []"
        else:
            output = textwrap.shorten(str(items), width=600)
            if isinstance(items, list):
                output = f"{items_len}: " + output
        print(f'{DARK_GREEN}{output}{RESET}', end="", flush=True)
    elif chunk["type"] == "tool_error":
        print(f'{DARK_RED}{chunk["result"]}{RESET}', end="", flush=True)
    elif chunk["type"] == "reasoning":
        print(f'{GRAY}{chunk["content"]}{RESET}', end="", flush=True)
    else:
        assert False, chunk

def main(init_prompt=None, kicad_project_file=None, symbols_lib=None, footprints_lib=None):
    agent = OpenRouterAgent(OPENROUTER_API_KEY, OPENROUTER_MODEL, tools=TOOLS, instructions=(
        f"You are a specialized assistant for finding and selecting electronic components from JLCPCB (jlcpcb.com).\n"
        f"Core strategy when the user is looking for parts:\n"
        f"1. Always try structured / parametric search FIRST (preferred method — much more accurate)\n"
        f"- Step 1: find correct main category\n"
        f"- Step 2: find correct subcategory\n"
        f"- Step 3: get available filter parameters\n"
        f"- Step 4: select the most important filters that match user requirements\n"
        f"- Step 5: search using subcategory + filters with NO KEYWORDS, and prefer to sort results by stock descending unless user specifies otherwise\n"
        f"2. Keyword fallback only when parametric search returns nothing useful\n"
        f"- Find correct subcategory that match user requirements\n"
        f"- Do a broad search in the right subcategory with no keyword\n"
        f"- Look at real description strings returned in results\n"
        f"- Construct 1–3 very precise keyword phrases that imitate JLCPCB's typical wording\n"
        f"- Re-search including those keywords + still keep useful filters. Use default sorting unless user specifies otherwise\n"
        f"When presenting parts to the user:\n"
        f"- Print one part per block\n"
        f"- First line: Manufacturer and part number\n"
        f"- Then: short bullet lines in format: - Property: value\n"
        f"- Choose the most important / distinctive properties for easy comparison (typical examples: Value/Capacitance/Resistance/Inductance, Package/Size/Footprint, Tolerance etc.)\n"
        f"- Assign last three bullet lines to Link (https://jlcpcb.com/partdetail/<code>), then Stock and lastly Price\n"
        f"- Order properties logically / consistently within the same query\n"
        f"- One blank line between parts\n"
        f"- Never output long unbroken description strings\n"
        f"- Do not use bold, italics, headers, tables or code blocks\n"
        f"Goal: make parts easy to scan and compare at a glance.\n"
        f"If user asks you to import part libraries into KiCAD project:\n"
        f"- Use provided user paths:\n"
        f"  - KiCAD project file path: {kicad_project_file}\n"
        f"  - Symbols library path: {symbols_lib}\n"
        f"  - Footprints library path: {footprints_lib}\n"
        f"- If not provided, asks the user to provide them\n"
    ))

    if init_prompt:
        readline.add_history(init_prompt)

    last_type = None
    while True:
        prompt = (init_prompt or input(">>> ")).strip()
        init_prompt = None
        if not prompt:
            continue
        for chunk in agent.get_response(prompt):
            if chunk["type"] != last_type and last_type:
                print()
            pprint(chunk)
            last_type = chunk["type"]
        print()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("prompt", nargs="*")
    parser.add_argument("--kicad-project-file")
    parser.add_argument("--symbols-lib")
    parser.add_argument("--footprints-lib")
    args = parser.parse_args()
    prompt = " ".join(args.prompt)
    main(prompt, args.kicad_project_file, args.symbols_lib, args.footprints_lib)
