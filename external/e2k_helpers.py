from external import easyeda2kicad as e2k
from external.easyeda2kicad.helpers import add_component_in_symbol_lib_file, sanitize_for_regex
import re

def e2k_download_3d_model(lib_path, cad_data):
    model = e2k.Easyeda3dModelImporter(cad_data, download_raw_3d_model=True)
    is_smd = bool(cad_data.get("SMT")) and "-TH_" not in cad_data.get("packageDetail", {}).get("title", "")
    fp_type = "smd" if is_smd else "tht"
    exporter = e2k.Exporter3dModelKicad(model.output, fp_type=fp_type)
    model_3d_path = lib_path / f"{model.output.name}.step"
    with model_3d_path.open("wb") as f:
        f.write(exporter.output_step)
    return model_3d_path

def e2k_add_footprint_to_lib(lib_path, cad_data, model_3d_path):
    importer = e2k.EasyedaFootprintImporter(easyeda_cp_cad_data=cad_data)
    easyeda_footprint = importer.get_footprint()
    ki_footprint = e2k.ExporterFootprintKicad(footprint=easyeda_footprint)
    footprint_filename = f"{easyeda_footprint.info.name}.kicad_mod"
    ki_footprint.export_new(
        footprint_full_path=f"{lib_path}/{footprint_filename}",
        model_3d_path=model_3d_path,
    )

def e2k_add_symbol_to_lib(lib_path, cad_data, footprint_lib_path):
    importer = e2k.EasyedaSymbolImporter(easyeda_cp_cad_data=cad_data)
    easyeda_symbol = importer.get_symbol()

    easyeda_sub_symbols = []
    for cad_data_subpart in cad_data.get("subparts", []):
        importer = e2k.EasyedaSymbolImporter(easyeda_cp_cad_data=cad_data_subpart)
        easyeda_sub_symbols.append(importer.get_symbol())

    exporter = e2k.ExporterSymbolKicad(symbol=easyeda_symbol, kicad_version=e2k.KicadVersion.v6)
    kicad_symbol_lib = exporter.export(footprint_lib_name=footprint_lib_path)

    kicad_sub_symbols_lib = []
    for symbol in easyeda_sub_symbols:
        exporter = e2k.ExporterSymbolKicad(symbol=symbol, kicad_version=e2k.KicadVersion.v6)
        kicad_sub_symbols_lib.append(exporter.export(footprint_lib_name=footprint_lib_path))

    if kicad_sub_symbols_lib:
        sub_units = []
        for i, sub_component_content in enumerate(kicad_sub_symbols_lib, 1):
            pattern = rf'( +)\(symbol "{sanitize_for_regex(easyeda_symbol.info.name)}_0_1".*?\n\1\)(?=\n)'
            match = re.search(pattern, sub_component_content, re.DOTALL)
            if match:
                renamed = match.group(0).replace(
                    f'"{easyeda_symbol.info.name}_0_1"',
                    f'"{easyeda_symbol.info.name}_{i}_1"',
                )
                sub_units.append(renamed)
        if sub_units:
            empty_unit_pattern = rf'( *)\(symbol "{sanitize_for_regex(easyeda_symbol.info.name)}_0_1".*?\n\1\)'
            replacement_text = "\n".join(sub_units)
            kicad_symbol_lib = re.sub(
                empty_unit_pattern,
                replacement_text,
                kicad_symbol_lib,
                count=1,
                flags=re.DOTALL,
            )

    add_component_in_symbol_lib_file(
        lib_path=lib_path,
        component_content=kicad_symbol_lib,
        kicad_version=e2k.KicadVersion.v6,
    )
