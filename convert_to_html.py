import markdown
import os

# Read Markdown
with open("Proje_Raporu.md", "r", encoding="utf-8") as f:
    text = f.read()

# Convert to HTML
html_content = markdown.markdown(text, extensions=['tables'])

# Add CSS for Report Styling
styled_html = f"""
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <title>Proje Raporu</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            max-width: 800px;
            margin: 0 auto;
            padding: 40px;
            color: #333;
        }}
        h1 {{ color: #2c3e50; border-bottom: 2px solid #3498db; padding-bottom: 10px; }}
        h2 {{ color: #2c3e50; margin-top: 30px; border-bottom: 1px solid #eee; padding-bottom: 5px; }}
        h3 {{ color: #e67e22; margin-top: 20px; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
        code {{ background-color: #f9f9f9; padding: 2px 5px; border-radius: 3px; font-family: monospace; }}
        blockquote {{ border-left: 4px solid #3498db; margin: 0; padding-left: 15px; color: #7f8c8d; }}
        @media print {{
            body {{ padding: 0; }}
            @page {{ margin: 2cm; }}
        }}
    </style>
</head>
<body>
    {html_content}
</body>
</html>
"""

# Save HTML
with open("Proje_Raporu.html", "w", encoding="utf-8") as f:
    f.write(styled_html)

print("HTML oluşturuldu: Proje_Raporu.html")
print("Lütfen bu dosyayı tarayıcıda açıp Yazdır (Ctrl+P) -> PDF Olarak Kaydet diyerek kaydedin.")
