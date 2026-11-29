import pytest
from utils.tags import extract_cue_tags

def test_extract_cue_tags_parsing(tmp_path):
    # 1. Preparar el contenido del archivo CUE basado en el ejemplo proporcionado
    cue_content = (
        'REM GENRE Alternative\n'
        'REM DATE 1995\n'
        'REM DISCID A40A670C\n'
        'REM COMMENT "ExactAudioCopy v1.0b3"\n'
        'PERFORMER "Fobia"\n'
        'TITLE "Amor Chiquito"\n'
        'FILE "Fobia - Amor Chiquito.flac" WAVE\n'
        '  TRACK 01 AUDIO\n'
        '    TITLE "Revolución sin Manos"\n'
        '    PERFORMER "Fobia"\n'
        '    ISRC MXF019501829\n'
        '    INDEX 01 00:00:00\n'
        '  TRACK 02 AUDIO\n'
        '    TITLE "Descontrol"\n'
        '    PERFORMER "Fobia"\n'
        '    ISRC MXF019501830\n'
        '    INDEX 00 04:17:18\n'
        '    INDEX 01 04:18:18\n'
        '  TRACK 03 AUDIO\n'
        '    TITLE "Vestida para Matar"\n'
        '    PERFORMER "Fobia"\n'
        '    ISRC MXF019501831\n'
        '    INDEX 01 09:17:66\n'
        '  TRACK 04 AUDIO\n'
        '    TITLE "Hipnotízame"\n'
        '    PERFORMER "Fobia"\n'
        '    ISRC MXF019501832\n'
        '    INDEX 00 12:57:36\n'
        '    INDEX 01 12:58:36\n'
    )
    
    # Crear un archivo temporal real para que la función pueda abrirlo
    cue_file = tmp_path / "test_album.cue"
    cue_file.write_text(cue_content, encoding="utf-8")

    # 2. Ejecutar la función
    results = extract_cue_tags(str(cue_file))

    # 3. Aserciones (Verificaciones)
    assert len(results) == 4

    # Verificar Track 01: Inicio en 0, Fin en el inicio del Track 02
    assert results[0].tracknumber == "01"
    assert results[0].title == "Revolución sin Manos"
    assert results[0].ss == "00:00:00"
    assert results[0].to == "04:18:18"
    assert results[0].album == "Amor Chiquito"
    assert results[0].artist == "Fobia"
    assert results[0].genre == "Alternative"
    assert results[0].date == "1995"

    # Verificar Track 02: Uso de INDEX 01 ignorando el INDEX 00
    assert results[1].tracknumber == "02"
    assert results[1].ss == "04:18:18"
    assert results[1].to == "09:17:66"

    # Verificar Track 04: Al ser el último, el tiempo "to" debe quedar vacío
    assert results[3].tracknumber == "04"
    assert results[3].title == "Hipnotízame"
    assert results[3].ss == "12:58:36"
    assert results[3].to == ""