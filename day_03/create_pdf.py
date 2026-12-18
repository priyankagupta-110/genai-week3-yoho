import os
from fpdf import FPDF

os.makedirs("data", exist_ok=True)

pdf = FPDF()
pdf.set_auto_page_break(auto=True, margin=15)

policies = [
    ("Page 1: Welcome & Company Overview", "Welcome to Yoho Technologies. This Employee Handbook outlines our core workplace policies, code of conduct, and employee benefits effective for the current fiscal year."),
    ("Page 2: Employment Classification", "Employees are categorized as Full-Time, Part-Time, Probationary, or Contract staff. Full-time employees work 40 hours per week across five working days."),
    ("Page 3: Onboarding & Verification", "All new hires must submit government-issued ID, educational certificates, and prior employment relieving letters within 7 days of joining."),
    ("Page 4: Standard Office Working Hours", "Standard office timings are from 9:30 AM to 6:30 PM, Monday through Friday, including a 1-hour lunch break. Core collaboration hours are 11:00 AM to 4:00 PM."),
    ("Page 5: Attendance & Punctuality", "Employees must log attendance via the HR portal daily. Arriving more than 15 minutes past 9:30 AM three times in a month results in a half-day leave deduction."),
    ("Page 6: Dress Code Policy", "Smart business casual attire is required Monday through Thursday. On Fridays, employees may wear casual attire such as jeans and T-shirts without offensive graphics."),
    ("Page 7: Casual Leave Policy", "Full-time employees are entitled to 12 casual leaves per year, credited at 1 day per month. Unused casual leaves cannot be carried forward to the next calendar year."),
    ("Page 8: Sick Leave Policy", "Employees receive 10 paid sick leaves annually. To claim sick leave for more than 2 consecutive days, a registered medical practitioner's certificate must be uploaded."),
    ("Page 9: Maternity & Paternity Leave", "Female employees who have completed 80 days of service are eligible for 26 weeks of paid maternity leave. Male employees are eligible for 10 days of paid paternity leave."),
    ("Page 10: Public & National Holidays", "The company observes 12 paid public holidays per calendar year, including Republic Day, Independence Day, Gandhi Jayanti, and regional festival holidays."),
    ("Page 11: Work From Home (WFH) Policy", "Hybrid work is permitted up to 2 days per week with prior manager approval. Employees must remain reachable on Slack and Microsoft Teams during core hours."),
    ("Page 12: Internet & Expense Reimbursement", "Employees working remotely can claim up to Rs. 1,500 per month toward broadband internet expenses by submitting valid GST invoices before the 25th of each month."),
    ("Page 13: Domestic & International Travel", "Domestic flight bookings require manager approval. All international business travel requires written sign-off from the Department Head and VP of Operations."),
    ("Page 14: Resignation & Notice Period", "Confirmed full-time employees must serve a 60-day notice period upon resignation. Employees currently in their 6-month probation period have a 15-day notice period."),
    ("Page 15: Performance Appraisals", "Annual performance reviews are conducted every April. Promotions and salary revisions take effect from May 1st based on KPI achievement."),
    ("Page 16: Information Security & Laptops", "Company laptops must not be left unattended in public spaces. Installing unauthorized third-party software or sharing login credentials is strictly prohibited."),
    ("Page 17: Social Media & Confidentiality", "Employees must not disclose proprietary source code, client names, or internal financial metrics on public social media platforms."),
    ("Page 18: Anti-Harassment & Workplace Safety", "Yoho Technologies maintains a zero-tolerance policy toward workplace harassment. Complaints can be reported confidentially to the Internal Complaints Committee (ICC)."),
    ("Page 19: Lost ID Cards & Office Access", "Access badges must be worn visibly inside the office premises. Losing an ID card must be reported immediately to security; a replacement fee of Rs. 500 applies."),
    ("Page 20: Exit Clearance & Final Settlement", "Upon separation, employees must return all company hardware and ID cards. Full and final settlement is processed within 45 days of the last working day.")
]

for title, body in policies:
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 12, title, ln=True)
    pdf.ln(5)
    pdf.set_font("Helvetica", "", 12)
    expanded_body = (body + "\n\n") * 6
    pdf.multi_cell(0, 8, expanded_body)

pdf.output("data/hr_policy.pdf")
print("Generated 20-page data/hr_policy.pdf successfully!")