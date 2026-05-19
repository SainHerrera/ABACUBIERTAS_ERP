import csv
from io import StringIO, BytesIO


class DocumentacionService:

    @staticmethod
    def exportar_csv(datos: list[dict], columnas: list[str]) -> str:
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(columnas)
        for fila in datos:
            writer.writerow([fila.get(col, "") for col in columnas])
        return output.getvalue()

    @staticmethod
    def exportar_excel(datos: list[dict], columnas: list[str], nombre_hoja: str = "Export") -> BytesIO:
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
        except ImportError:
            raise ImportError("openpyxl is required for Excel export. Install it with: pip install openpyxl")

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = nombre_hoja[:31]

        header_font = Font(bold=True, color="FFFFFF", size=11)
        header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        thin_border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin"),
        )

        for col_idx, col_name in enumerate(columnas, 1):
            cell = ws.cell(row=1, column=col_idx, value=col_name)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
            cell.border = thin_border

        for row_idx, fila in enumerate(datos, 2):
            for col_idx, col_name in enumerate(columnas, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=fila.get(col_name, ""))
                cell.border = thin_border
                cell.alignment = Alignment(horizontal="center" if isinstance(cell.value, (int, float)) else "left")

        for col_idx, col_name in enumerate(columnas, 1):
            max_len = len(str(col_name))
            for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=col_idx, max_col=col_idx):
                for cell in row:
                    if cell.value:
                        max_len = max(max_len, len(str(cell.value)))
            ws.column_dimensions[chr(64 + col_idx) if col_idx <= 26 else "A"].width = min(max_len + 3, 60)

        output = BytesIO()
        wb.save(output)
        output.seek(0)
        return output

    @staticmethod
    def generar_reporte_html(titulo: str, columnas: list[str], filas: list[dict]) -> str:
        encabezados = "".join(f"<th>{c}</th>" for c in columnas)
        cuerpo = ""
        for fila in filas:
            celdas = "".join(f"<td>{str(fila.get(col, ''))}</td>" for col in columnas)
            cuerpo += f"<tr>{celdas}</tr>"

        return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>{titulo}</title>
<style>
  @media print {{ body {{ margin: 0; padding: 15px; }} }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 20px; }}
  h1 {{ color: #2F5496; border-bottom: 2px solid #2F5496; padding-bottom: 8px; }}
  table {{ border-collapse: collapse; width: 100%; margin-top: 15px; }}
  th {{ background: #2F5496; color: #fff; padding: 8px 10px; text-align: left; font-size: 13px; }}
  td {{ padding: 6px 10px; border-bottom: 1px solid #ddd; font-size: 12px; }}
  tr:hover {{ background: #f5f5f5; }}
  .footer {{ margin-top: 20px; font-size: 11px; color: #888; text-align: center; }}
</style>
</head>
<body>
<h1>{titulo}</h1>
<table><thead><tr>{encabezados}</tr></thead><tbody>{cuerpo}</tbody></table>
<div class="footer">Generado por Abacubiertas ERP — {__import__('datetime').datetime.now().strftime('%d/%m/%Y %H:%M')}</div>
</body>
</html>"""

    @staticmethod
    def generar_comprobante_html(
        titulo: str,
        encabezado: dict[str, str],
        lineas: list[dict],
        totales: dict[str, str],
    ) -> str:
        lineas_html = ""
        for i, linea in enumerate(lineas, 1):
            lineas_html += (
                f"<tr>"
                f"<td>{i}</td>"
                f"<td>{linea.get('descripcion', '')}</td>"
                f"<td style='text-align:center'>{linea.get('cantidad', '')}</td>"
                f"<td style='text-align:right'>{linea.get('precio_unitario', '')}</td>"
                f"<td style='text-align:right'>{linea.get('descuento', 0)}</td>"
                f"<td style='text-align:right'>{linea.get('subtotal', '')}</td>"
                f"</tr>"
            )

        enc_html = "".join(f"<p><strong>{k}:</strong> {v}</p>" for k, v in encabezado.items())
        totales_html = ""
        for k, v in totales.items():
            totales_html += f"<tr><td style='text-align:right;font-weight:bold'>{k}</td><td style='text-align:right;font-weight:bold'>{v}</td></tr>"

        return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<title>{titulo}</title>
<style>
  @media print {{ body {{ margin: 0; padding: 15px; }} }}
  body {{ font-family: 'Segoe UI', Arial, sans-serif; margin: 20px; max-width: 800px; }}
  h1 {{ color: #2F5496; text-align: center; margin-bottom: 5px; }}
  .header-info {{ display: flex; justify-content: space-between; margin: 15px 0; padding: 10px; background: #f8f9fa; border-radius: 5px; }}
  .header-info p {{ margin: 3px 0; font-size: 13px; }}
  table {{ border-collapse: collapse; width: 100%; margin-top: 10px; }}
  th {{ background: #2F5496; color: #fff; padding: 8px 10px; text-align: left; font-size: 13px; }}
  td {{ padding: 6px 10px; border-bottom: 1px solid #ddd; font-size: 12px; }}
  .totals {{ margin-top: 15px; margin-left: auto; width: 300px; }}
  .totals td {{ padding: 5px 10px; }}
  .footer {{ margin-top: 30px; font-size: 11px; color: #888; text-align: center; border-top: 1px solid #ddd; padding-top: 10px; }}
  .btn-print {{ display: block; margin: 20px auto; padding: 10px 25px; background: #2F5496; color: #fff; border: none; border-radius: 5px; font-size: 14px; cursor: pointer; }}
  .btn-print:hover {{ background: #1a3a6e; }}
  @media print {{ .btn-print {{ display: none; }} }}
</style>
</head>
<body>
<button class="btn-print" onclick="window.print()">🖨 Imprimir / Guardar PDF</button>
<h1>{titulo}</h1>
<div class="header-info">{enc_html}</div>
<table><thead><tr><th>#</th><th>Descripción</th><th>Cant.</th><th>P. Unit.</th><th>Desc.</th><th>Subtotal</th></tr></thead><tbody>{lineas_html}</tbody></table>
<table class="totals">{totales_html}</table>
<div class="footer">Generado por Abacubiertas ERP — {__import__('datetime').datetime.now().strftime('%d/%m/%Y %H:%M')}</div>
</body>
</html>"""
