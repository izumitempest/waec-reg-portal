import sys
import time
import uuid
import os
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, IntPrompt
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.theme import Theme
from rich.layout import Layout
from rich.align import Align
from rich import print as rprint

from models import Candidate, add_candidate, load_candidates, SUBJECTS, export_to_csv

# ASCII Logo
# LOGO = r"""
# [bold cyan]
#  __      __   ______     _______  ______  
# |  |    |  | /      \   |   ____||      | 
# |  |    |  |/  ____  \  |  |__   |  ,----' 
# |  | /\ |  |  /  __  \  |   __|  |  |     
# |  |/  \|  | /  /  \  \ |  |____ |  `----. 
# |___/  \___|/__/    \__\|_______| \______|
                                      
#     [yellow]WAEC REGISTRATION PORTAL[/yellow]
# [/bold cyan]
# """

waec_theme = Theme({
    "info": "cyan",
    "warning": "yellow",
    "error": "bold red",
    "success": "bold green",
    "header": "bold magenta",
})

console = Console(theme=waec_theme)

def display_welcome():
    console.print(Align.center("[bold]WAEC[/bold]"))
    console.print(Align.center("[italic white]Official Portal for Candidate Enrollment[/italic white]"), style="dim")
    console.print("\n")

def main_menu():
    while True:
        console.clear()
        display_welcome()
        
        table = Table(show_header=False, box=None)
        table.add_row("[1] Candidate Registration", style="green")
        table.add_row("[2] Candidate Login (Dashboard)", style="cyan")
        table.add_row("[3] Admin Portal (Advanced)", style="magenta")
        table.add_row("[4] Exit", style="red")
        
        console.print(Align.center(Panel(table, title="Main Menu", border_style="cyan", padding=(1, 5))))
        
        choice = Prompt.ask("Select an option", choices=["1", "2", "3", "4"])
        
        if choice == "1":
            register_candidate()
        elif choice == "2":
            candidate_login()
        elif choice == "3":
            admin_portal()
        elif choice == "4":
            console.print("[yellow]Exiting portal. Goodbye![/yellow]")
            sys.exit()

def register_candidate():
    console.clear()
    display_welcome()
    console.print(Panel("Candidate Registration Form", border_style="green", expand=False))
    
    full_name = Prompt.ask("Enter Full Name")
    
    while True:
        dob = Prompt.ask("Enter Date of Birth (DD/MM/YYYY)")
        try:
            dob_dt = datetime.strptime(dob, "%d/%m/%Y")
            today = datetime.today()
            age = today.year - dob_dt.year - ((today.month, today.day) < (dob_dt.month, dob_dt.day))
            
            if age < 15:
                console.print(f"[error]Registration Failed: Minimum age is 15. Your age: {age}[/error]")
                if Prompt.ask("Try a different DOB?", choices=["y", "n"]) == "n":
                    return
                continue
            break
        except ValueError:
            console.print("[error]Invalid Date Format! Use DD/MM/YYYY[/error]")

    gender = Prompt.ask("Select Gender", choices=["Male", "Female"])
    school = Prompt.ask("Enter School Name")
    
    console.print("\n[header]Subject Selection (Min: 7, Max: 9)[/header]")
    available_subjects = [s for s in SUBJECTS if s not in ["Mathematics", "English Language"]]
    selected_subjects = ["Mathematics", "English Language"]
    
    console.print(f"Compulsory subjects added: [green]Mathematics, English Language[/green]")
    
    while len(selected_subjects) < 9:
        subject_table = Table(title="Available Subjects", show_header=True, header_style="bold cyan")
        subject_table.add_column("S/N", justify="right")
        subject_table.add_column("Subject Name")
        
        for i, sub in enumerate(available_subjects, 1):
            subject_table.add_row(str(i), sub)
            
        console.print(subject_table)
        console.print(f"Selected: [green]{', '.join(selected_subjects)}[/green] ({len(selected_subjects)}/9)")
        
        if len(selected_subjects) >= 7:
            console.print("[info]Tip: Enter 'done' to finish selection.[/info]")
            
        sub_choice = Prompt.ask("Select a subject number or 'done'")
        
        if sub_choice.lower() == 'done':
            if len(selected_subjects) < 7:
                console.print("[error]You must select at least 7 subjects![/error]")
                continue
            else:
                break
        
        try:
            idx = int(sub_choice) - 1
            if 0 <= idx < len(available_subjects):
                selected = available_subjects.pop(idx)
                selected_subjects.append(selected)
            else:
                console.print("[error]Invalid subject number![/error]")
        except ValueError:
            console.print("[error]Please enter a valid number or 'done'.[/error]")

    reg_id = f"WAEC-{uuid.uuid4().hex[:8].upper()}"
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        transient=True,
    ) as progress:
        task1 = progress.add_task("[cyan]Submitting to WAEC Database...", total=100)
        while not progress.finished:
            progress.update(task1, advance=10)
            time.sleep(0.1)
            
    candidate = Candidate(
        registration_id=reg_id,
        full_name=full_name,
        dob=dob,
        gender=gender,
        school=school,
        subjects=selected_subjects
    )
    
    add_candidate(candidate)
    
    console.print(Panel(
        f"[success]Registration Successful![/success]\n\n"
        f"Registration ID: [bold yellow]{reg_id}[/bold yellow]\n"
        f"Name: [white]{full_name}[/white]\n"
        f"Age: [white]{candidate.age}[/white]\n"
        f"School: [white]{school}[/white]",
        title="Confirmation",
        border_style="bold green"
    ))
    Prompt.ask("\nPress Enter to return to main menu")

def candidate_login():
    console.clear()
    display_welcome()
    reg_id = Prompt.ask("Enter your Registration ID (e.g., WAEC-XXXXXXX)")
    
    candidates = load_candidates()
    candidate = next((c for c in candidates if c.registration_id == reg_id), None)
    
    if not candidate:
        console.print("[error]Candidate not found![/error]")
        Prompt.ask("Press Enter to return")
        return
    
    candidate_dashboard(candidate)

def candidate_dashboard(candidate: Candidate):
    while True:
        console.clear()
        display_welcome()
        
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="body")
        )
        layout["body"].split_row(
            Layout(name="info", ratio=1),
            Layout(name="subjects", ratio=1)
        )
        
        layout["header"].update(Panel(f"Welcome, [bold yellow]{candidate.full_name}[/bold yellow]", border_style="blue"))
        
        info_table = Table(show_header=False, box=None)
        info_table.add_row("Reg ID:", f"[cyan]{candidate.registration_id}[/cyan]")
        info_table.add_row("DOB:", candidate.dob)
        info_table.add_row("Age:", str(candidate.age))
        info_table.add_row("Gender:", candidate.gender)
        info_table.add_row("School:", candidate.school)
        info_table.add_row("Status:", f"[green]{candidate.status}[/green]")
        
        layout["body"]["info"].update(Panel(info_table, title="Personal Information", border_style="green"))
        
        sub_table = Table(show_header=False, box=None)
        for s in candidate.subjects:
            sub_table.add_row(f"• {s}")
        
        layout["body"]["subjects"].update(Panel(sub_table, title="Registered Subjects", border_style="magenta"))
        
        console.print(layout)
        
        console.print("\n[1] Print Examination Slip")
        console.print("[2] Logout")
        
        choice = Prompt.ask("Action", choices=["1", "2"])
        
        if choice == "1":
            print_slip(candidate)
        else:
            break

def print_slip(candidate: Candidate):
    console.print("[info]Generating Examination Slip...[/info]")
    time.sleep(1)
    
    slip_content = f"""
============================================================
              WEST AFRICAN EXAMINATIONS COUNCIL
                   EXAMINATION SLIP
============================================================
REGISTRATION ID: {candidate.registration_id}
FULL NAME:       {candidate.full_name.upper()}
DATE OF BIRTH:   {candidate.dob}
GENDER:          {candidate.gender.upper()}
SCHOOL:          {candidate.school.upper()}
------------------------------------------------------------
REGISTERED SUBJECTS:
"""
    for s in candidate.subjects:
        slip_content += f"- {s}\n"
    slip_content += "============================================================\n"
    
    filename = f"slip_{candidate.registration_id}.txt"
    with open(filename, "w") as f:
        f.write(slip_content)
    
    console.print(f"[success]Slip generated and saved as {filename}[/success]")
    
    # Show preview
    console.print(Panel(slip_content, title="Examination Slip Preview", border_style="yellow"))
    Prompt.ask("Press Enter to continue")

def admin_portal():
    while True:
        console.clear()
        display_welcome()
        
        table = Table(show_header=False, box=None)
        table.add_row("[1] View All Candidates")
        table.add_row("[2] Search Candidate")
        table.add_row("[3] Enrollment Statistics")
        table.add_row("[4] Export to CSV")
        table.add_row("[5] Back to Main Menu")
        
        console.print(Align.center(Panel(table, title="Admin Dashboard", border_style="magenta")))
        
        choice = Prompt.ask("Select an option", choices=["1", "2", "3", "4", "5"])
        
        if choice == "1":
            view_candidates()
        elif choice == "2":
            search_candidate()
        elif choice == "3":
            show_statistics()
        elif choice == "4":
            if export_to_csv():
                console.print("[success]Exported successfully to candidates_export.csv[/success]")
            else:
                console.print("[error]No data to export![/error]")
            Prompt.ask("Press Enter to continue")
        elif choice == "5":
            break

def view_candidates():
    console.clear()
    candidates = load_candidates()
    
    if not candidates:
        console.print("[warning]No candidates registered yet.[/warning]")
    else:
        table = Table(title="Registered Candidates List", header_style="bold magenta")
        table.add_column("Reg ID", style="dim")
        table.add_column("Full Name")
        table.add_column("Age", justify="center")
        table.add_column("Gender")
        table.add_column("School")
        
        for c in candidates:
            table.add_row(c.registration_id, c.full_name, str(c.age), c.gender, c.school)
        
        console.print(table)
    
    Prompt.ask("\nPress Enter to return")

def search_candidate():
    query = Prompt.ask("Enter name or Registration ID to search").lower()
    candidates = load_candidates()
    results = [c for c in candidates if query in c.full_name.lower() or query in c.registration_id.lower()]
    
    if not results:
        console.print("[error]No matching candidates found.[/error]")
    else:
        table = Table(title=f"Search Results for '{query}'", header_style="bold green")
        table.add_column("Reg ID")
        table.add_column("Full Name")
        table.add_column("School")
        for c in results:
            table.add_row(c.registration_id, c.full_name, c.school)
        console.print(table)
    
    Prompt.ask("\nPress Enter to return")

def show_statistics():
    candidates = load_candidates()
    if not candidates:
        console.print("[error]No data available for statistics.[/error]")
        Prompt.ask("Press Enter to return")
        return
    
    total = len(candidates)
    males = len([c for c in candidates if c.gender == "Male"])
    females = len([c for c in candidates if c.gender == "Female"])
    
    sub_counts = {}
    for c in candidates:
        for s in c.subjects:
            sub_counts[s] = sub_counts.get(s, 0) + 1
    
    console.print(Panel(f"Total Enrollment: [bold cyan]{total}[/bold cyan]", border_style="blue"))
    
    gender_table = Table(title="Gender Distribution")
    gender_table.add_column("Gender")
    gender_table.add_column("Count")
    gender_table.add_column("Percentage")
    gender_table.add_row("Male", str(males), f"{(males/total)*100:.1f}%")
    gender_table.add_row("Female", str(females), f"{(females/total)*100:.1f}%")
    
    console.print(gender_table)
    
    pop_sub_table = Table(title="Top 5 Popular Electives")
    pop_sub_table.add_column("Subject")
    pop_sub_table.add_column("Enrollment")
    
    sorted_subs = sorted(sub_counts.items(), key=lambda x: x[1], reverse=True)
    # Exclude compulsory from ranking list
    electives = [item for item in sorted_subs if item[0] not in ["Mathematics", "English Language"]]
    
    for sub, count in electives[:5]:
        pop_sub_table.add_row(sub, str(count))
    
    console.print(pop_sub_table)
    Prompt.ask("\nPress Enter to return")

if __name__ == "__main__":
    try:
        main_menu()
    except KeyboardInterrupt:
        console.print("\n[yellow]Portal closed by user.[/yellow]")
        sys.exit()
