import tkinter as tk
from tkinter import ttk, messagebox
import threading
import random
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors

# ==========================================
# 1. CORE LOGIC & ALGORITHM
# ==========================================
def get_extra_counts():
    while True:
        extra_counts = [[0]*9 for _ in range(6)]
        col_targets = [3, 4, 4, 4, 4, 4, 4, 4, 5]
        valid = True
        for r in range(6):
            cols = list(range(9))
            cols.sort(key=lambda c: col_targets[c] + random.random(), reverse=True)
            for i in range(6):
                c = cols[i]
                if col_targets[c] <= 0: valid = False
                extra_counts[r][c] = 1
                col_targets[c] -= 1
        if valid and sum(col_targets) == 0:
            return extra_counts

def generate_ticket_matrix(counts):
    matrix = [[0]*9 for _ in range(3)]
    def solve(r, c, row_sums, col_sums):
        if r == 3: return True
        next_c = (c + 1) % 9
        next_r = r + 1 if next_c == 0 else r
        options = [0, 1]
        random.shuffle(options)
        for opt in options:
            if opt == 1:
                if row_sums[r] < 5 and col_sums[c] < counts[c]:
                    matrix[r][c] = 1
                    row_sums[r] += 1
                    col_sums[c] += 1
                    if solve(next_r, next_c, row_sums, col_sums): return True
                    matrix[r][c] = 0
                    row_sums[r] -= 1
                    col_sums[c] -= 1
            else:
                if row_sums[r] + (8 - c) >= 5 and col_sums[c] + (2 - r) >= counts[c]:
                    if solve(next_r, next_c, row_sums, col_sums): return True
        return False
    solve(0, 0, [0,0,0], [0]*9)
    return matrix

def generate_sheet():
    extra_counts = get_extra_counts()
    ticket_col_counts = [[1 + extra_counts[r][c] for c in range(9)] for r in range(6)]
    ticket_matrices = [generate_ticket_matrix(t_counts) for t_counts in ticket_col_counts]
        
    col_pools = [
        list(range(1, 10)),   list(range(10, 20)), list(range(20, 30)),
        list(range(30, 40)),  list(range(40, 50)), list(range(50, 60)),
        list(range(60, 70)),  list(range(70, 80)), list(range(80, 91))
    ]
    for pool in col_pools: random.shuffle(pool)
        
    sheet = []
    for t_idx, matrix in enumerate(ticket_matrices):
        ticket = [[""]*9 for _ in range(3)]
        for c in range(9):
            count = ticket_col_counts[t_idx][c]
            nums = col_pools[c][:count]
            col_pools[c] = col_pools[c][count:]
            nums.sort()
            num_idx = 0
            for r in range(3):
                if matrix[r][c] == 1:
                    ticket[r][c] = str(nums[num_idx])
                    num_idx += 1
        sheet.append(ticket)
    return sheet

# ==========================================
# 2. VALIDATION AUDITOR
# ==========================================
def validate_generated_data(all_sheets):
    """Audits the generated sheets to ensure 100% adherence to Housie rules."""
    num_sheets = len(all_sheets)
    total_tickets = num_sheets * 6
    all_tickets_set = set()
    matrix_shapes_set = set()
    
    passed_1_to_90_rule = True
    passed_row_rule = True
    passed_sort_rule = True
    
    for sheet in all_sheets:
        sheet_numbers = []
        for ticket in sheet:
            flat_ticket = []
            shape = []
            for r in range(3):
                row_nums = 0
                for c in range(9):
                    val = ticket[r][c]
                    if val != "":
                        flat_ticket.append(int(val))
                        sheet_numbers.append(int(val))
                        row_nums += 1
                        shape.append(1)
                    else:
                        flat_ticket.append(0)
                        shape.append(0)
                if row_nums != 5:
                    passed_row_rule = False
            
            all_tickets_set.add(tuple(flat_ticket))
            matrix_shapes_set.add(tuple(shape))
            
            for c in range(9):
                col_vals = [int(ticket[r][c]) for r in range(3) if ticket[r][c] != ""]
                if col_vals != sorted(col_vals):
                    passed_sort_rule = False
                    
        if sorted(sheet_numbers) != list(range(1, 91)):
            passed_1_to_90_rule = False

    unique_count = len(all_tickets_set)
    
    # Format the report string to display in the UI
    report = (
        f"--- VALIDATION REPORT ---\n"
        f"• Uniqueness: {'✅ PASS' if unique_count == total_tickets else '❌ FAIL'} ({unique_count}/{total_tickets} unique)\n"
        f"• 1-90 Rule (Per Sheet): {'✅ PASS' if passed_1_to_90_rule else '❌ FAIL'}\n"
        f"• 5 Numbers/Row Rule: {'✅ PASS' if passed_row_rule else '❌ FAIL'}\n"
        f"• Columns Sorted Down: {'✅ PASS' if passed_sort_rule else '❌ FAIL'}\n"
        f"• Random Grid Shapes Used: {len(matrix_shapes_set)}"
    )
    return report

# ==========================================
# 3. PDF GENERATOR
# ==========================================
def create_premium_pdf(filename, num_sheets, progress_callback=None):
    c = canvas.Canvas(filename, pagesize=A4)
    width, height = A4 
    color_bg = colors.HexColor("#F8FAFC")         
    color_header = colors.HexColor("#1A5276")     
    color_empty_cell = colors.HexColor("#EAECEE") 
    color_grid = colors.HexColor("#7F8C8D")       
    
    all_generated_sheets = [] # Store sheets for validation
    
    for sheet_idx in range(num_sheets):
        if progress_callback:
            progress_callback(sheet_idx + 1, num_sheets)
            
        sheet = generate_sheet()
        all_generated_sheets.append(sheet) # Keep track for the auditor
        
        c.setFillColor(color_bg)
        c.rect(0, 0, width, height, fill=1, stroke=0)
        c.setStrokeColor(color_header)
        c.setLineWidth(3)
        c.rect(15, 15, width - 30, height - 30, fill=0, stroke=1)
        c.setFillColor(color_header)
        c.rect(15, height - 65, width - 30, 50, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 18)
        c.drawCentredString(width / 2.0, height - 48, f"HOUSIE |  SHEET {sheet_idx + 1}")
        
        y_position = height - 105 
        for t_idx, ticket in enumerate(sheet):
            c.setFont("Helvetica-Bold", 9)
            c.setFillColor(colors.HexColor("#34495E"))
            c.drawString((width - (48*9))/2, y_position, f"Ticket {t_idx + 1}")
            ticket_id = f"S{sheet_idx + 1:03d}-T{t_idx + 1}"
            c.drawRightString((width + (48*9))/2, y_position, ticket_id)
            
            t = Table(ticket, colWidths=[48]*9, rowHeights=[32]*3) 
            style = [
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,-1), 18),
                ('INNERGRID', (0,0), (-1,-1), 1, color_grid),
                ('BOX', (0,0), (-1,-1), 2, color_header),
            ]
            for r in range(3):
                for col in range(9):
                    if ticket[r][col] == "":
                        style.append(('BACKGROUND', (col, r), (col, r), color_empty_cell))
                    else:
                        style.append(('BACKGROUND', (col, r), (col, r), colors.white))
                        style.append(('TEXTCOLOR', (col, r), (col, r), color_header))
                        
            t.setStyle(TableStyle(style))
            t.wrapOn(c, width, height)
            t.drawOn(c, (width - (48*9))/2, y_position - 100) 
            y_position -= 120 
        c.showPage() 
    c.save()
    
    # Run the validation on the exact sheets we just drew to the PDF
    return validate_generated_data(all_generated_sheets)

# ==========================================
# 4. GUI APPLICATION SETUP
# ==========================================
class HousieApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Housie Ticket Generator")
        self.root.geometry("420x250")
        self.root.configure(padx=20, pady=20)
        
        style = ttk.Style()
        style.theme_use('clam')
        
        ttk.Label(root, text="Housie Ticket Generator", font=("Helvetica", 16, "bold")).pack(pady=(0, 15))
        
        frame_sheets = ttk.Frame(root)
        frame_sheets.pack(fill="x", pady=5)
        ttk.Label(frame_sheets, text="Number of Sheets (6 tickets each):", width=30).pack(side="left")
        self.sheets_var = tk.StringVar(value="150")
        ttk.Entry(frame_sheets, textvariable=self.sheets_var, width=10).pack(side="left")
        
        frame_file = ttk.Frame(root)
        frame_file.pack(fill="x", pady=5)
        ttk.Label(frame_file, text="Output File Name:", width=30).pack(side="left")
        self.file_var = tk.StringVar(value="Housie_Tickets.pdf")
        ttk.Entry(frame_file, textvariable=self.file_var, width=20).pack(side="left")
        
        self.btn_generate = ttk.Button(root, text="Generate & Validate Tickets", command=self.start_generation)
        self.btn_generate.pack(pady=15, fill="x")
        
        self.status_var = tk.StringVar(value="Ready.")
        self.lbl_status = ttk.Label(root, textvariable=self.status_var, foreground="gray")
        self.lbl_status.pack()

    def update_status(self, current, total):
        self.root.after(0, lambda: self.status_var.set(f"Generating sheet {current} of {total}... Please wait."))

    def generation_thread(self, num_sheets, filename):
        try:
            if not filename.lower().endswith('.pdf'):
                filename += '.pdf'
                
            self.root.after(0, lambda: self.status_var.set("Generating PDF and validating data..."))
            
            # This handles both creating the PDF and generating the validation report
            validation_report = create_premium_pdf(filename, num_sheets, self.update_status)
            
            self.root.after(0, lambda: self.status_var.set("Ready."))
            self.root.after(0, lambda: self.btn_generate.config(state="normal"))
            
            # Show the massive success message with the validation report included
            self.root.after(0, lambda: messagebox.showinfo(
                "Success!", 
                f"Successfully saved: {filename}\n\n{validation_report}"
            ))
            
        except Exception as e:
            self.root.after(0, lambda: self.status_var.set("Error occurred."))
            self.root.after(0, lambda: self.btn_generate.config(state="normal"))
            self.root.after(0, lambda: messagebox.showerror("Error", f"An error occurred:\n{str(e)}"))

    def start_generation(self):
        try:
            num_sheets = int(self.sheets_var.get())
            if num_sheets <= 0:
                raise ValueError("Number of sheets must be greater than 0.")
        except ValueError:
            messagebox.showwarning("Invalid Input", "Please enter a valid number for sheets.")
            return

        filename = self.file_var.get().strip()
        if not filename:
            messagebox.showwarning("Invalid Input", "Please enter a file name.")
            return

        self.btn_generate.config(state="disabled")
        
        thread = threading.Thread(target=self.generation_thread, args=(num_sheets, filename))
        thread.daemon = True
        thread.start()

# --- Run the App ---
if __name__ == "__main__":
    root = tk.Tk()
    app = HousieApp(root)
    root.mainloop()