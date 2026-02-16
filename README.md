# Premium Housie / Tambola Ticket Generator 

A Python-based desktop application that generates 100% mathematically validated, print-ready Housie (Bingo) tickets in high-quality PDF format. 

## Features
* **True Randomness:** Ensures no two tickets are identical.
* **Strict Rule Adherence:** Follows standard Tambola rules (15 numbers per ticket, exactly 5 per row, columns sorted top-to-bottom, numbers 1-90 distributed perfectly across sheets).
* **Built-in Auditor:** Automatically validates the mathematical integrity of every batch generated.
* **Premium PDF Output:** Generates A4 print-ready sheets with styled borders, headers, and shaded empty cells.
* **Easy GUI:** Built with Tkinter for a seamless user experience.

## Installation & Usage
1. Clone the repository:
   ```bash
   git clone [https://github.com/mohit1851/Housie-Ticket-Generator.git](https://github.com/mohit1851/Housie-Ticket-Generator.git)

2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt

3. Run the Application:
   ```bash
   python housie_app.py
## Building the .exe
To compile this into a standalone Windows executable, use PyInstaller:
   ```bash
   pyinstaller --onefile --windowed housie_app.py
