from flask import Flask, request, send_file, jsonify
from fpdf import FPDF
from io import BytesIO
from datetime import datetime
import traceback

app = Flask(__name__)

class TicketPDF(FPDF):
    def __init__(self, altura=100):
        super().__init__(format=(58, altura))
        self.set_auto_page_break(False)
        self.add_page()
        self.set_margins(2, 2, 2)

@app.route('/generar-ticket', methods=['GET', 'POST'])
def generar_ticket():
    try:
        ticket_id = request.args.get('ticketId', 'N/A')
        fecha = request.args.get('fecha', 'N/A')
        vendedor = request.args.get('vendedor', 'N/A')
        cliente = request.args.get('cliente', 'N/A')
        total = request.args.get('total', '0')
        productos_texto = request.args.get('productos', '')
        
        print(f"Recibido: ticketId={ticket_id}")
        
        # Parsear productos
        productos = []
        if productos_texto:
            items = productos_texto.split('||')
            for item in items:
                item = item.strip()
                if item:
                    partes = item.split('|')
                    if len(partes) >= 5:
                        productos.append({
                            'nombre': partes[0],
                            'talla': partes[1],
                            'cantidad': partes[2],
                            'precio': partes[3],
                            'subtotal': partes[4]
                        })
        
        print(f"Productos: {len(productos)}")
        
        # Calcular altura dinámica
        altura_base = 65
        altura_por_producto = 9
        altura_total = altura_base + (len(productos) * altura_por_producto)
        
        # Crear PDF con altura ajustada
        pdf = TicketPDF(altura=altura_total)
        pdf.set_font('Courier', 'B', 11)
        
        # HEADER
        pdf.cell(0, 4, 'El Gancho Rosa', new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.set_font('Courier', '', 7)
        pdf.cell(0, 3, 'Corredor Morelos , Local 84 y 86', new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.cell(0, 3, 'Tel: 55-3987-1280', new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.cell(0, 3, '='*32, new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.ln(1)
        
        # INFORMACIÓN
        pdf.set_font('Courier', '', 8)
        pdf.cell(0, 3, f'TICKET: {ticket_id}', new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 3, f'FECHA: {fecha}', new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 3, f'VENDEDOR: {vendedor}', new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 3, f'CLIENTE: {cliente}', new_x="LMARGIN", new_y="NEXT")
        pdf.cell(0, 3, '-'*32, new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.ln(1)
        
        # PRODUCTOS
        for p in productos:
            pdf.set_font('Courier', 'B', 8)
            nombre = p['nombre']
            if p['talla']:
                nombre += f" - {p['talla']}"
            pdf.cell(0, 3, nombre, new_x="LMARGIN", new_y="NEXT")
            
            pdf.set_font('Courier', '', 7)
            detalle = f"  {p['cantidad']} x ${p['precio']}"
            pdf.cell(30, 3, detalle, new_x="RIGHT", new_y="TOP")
            pdf.cell(0, 3, f"${p['subtotal']}", new_x="LMARGIN", new_y="NEXT", align='R')
        
        # TOTAL
        pdf.ln(1)
        pdf.cell(0, 3, '-'*32, new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.ln(1)
        pdf.set_font('Courier', 'B', 11)
        pdf.cell(0, 4, f'TOTAL: ${total}', new_x="LMARGIN", new_y="NEXT", align='R')
        pdf.ln(2)
        
        # FOOTER
        pdf.set_font('Courier', '', 7)
        pdf.cell(0, 3, '='*32, new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.cell(0, 3, 'GRACIAS POR TU COMPRA!', new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.cell(0, 3, 'VUELVE PRONTO!', new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.ln(1)
        pdf.cell(0, 3, '15 DIAS CAMBIOS CON', new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.cell(0, 3, 'TICKET DE COMPRA', new_x="LMARGIN", new_y="NEXT", align='C')
        pdf.ln(1)
        pdf.cell(0, 3, datetime.now().strftime('%d/%m/%Y %H:%M'), new_x="LMARGIN", new_y="NEXT", align='C')
        
        # Guardar en buffer
        buffer = BytesIO()
        pdf_output = pdf.output()
        buffer.write(pdf_output)
        buffer.seek(0)
        
        return send_file(
            buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f'Ticket_{ticket_id}.pdf'
        )
    
    except Exception as e:
        print(f"ERROR: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
