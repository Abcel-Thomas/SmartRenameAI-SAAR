from saar.naming import sanitize_stem, unique_name

def test_invalid_windows_characters():
    assert sanitize_stem("Invoice: March/2026?") == "Invoice_March_2026"

def test_reserved_windows_filename():
    assert sanitize_stem("CON") == "_CON"

def test_collision(tmp_path):
    (tmp_path/"Report.txt").write_text("occupied")
    assert unique_name(tmp_path, "Report", ".txt") == "Report_2.txt"
