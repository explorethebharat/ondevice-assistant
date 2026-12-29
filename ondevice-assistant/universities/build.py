"""Rebuild the scoring workbook. Edit the DATA rows, then: python universities/build.py (needs openpyxl)."""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

NIRF_SRC = "https://mycollegepath.in/india-top-100-universities-nirf-2025.html"
T = "https://theprint.in/ani-press-releases/"
# name, state, NIRF2025 rank, NIRF2025 score, compute, centre, adoption, sensitive, evidence, source URLs
DATA = [
("Manipal Academy of Higher Education","Karnataka",3,69.25,15,15,20,10,"IBM-MIT AI lab with GPU computing (Aug 2026); AI Centre of Excellence on Health; OpenAI partnership across teaching and research (Feb 2026)","https://www.manipal.edu/mu/news-events/mahe-partners-with-openai-to-integrate-artificial-intelligence-a.html ; https://www.tribuneindia.com/news/business/mit-blru-ibm-skillsbuild-launch-ai-lab-to-accelerate-research-and-democratise-ai-skills/"),
("BITS Pilani","Rajasthan",7,67.24,25,15,10,4,"APPCAIR AI centre with 2x H100 NVL per campus; AI+ campus announced in Amaravati (first batch 2027)","https://www.appcair.bits-pilani.ac.in/appcair-cloud-server.html ; https://www.mitsloanme.com/?p=7600"),
("Amrita Vishwa Vidyapeetham","Tamil Nadu",8,67.05,15,15,10,10,"School of Artificial Intelligence; GPU computing facility (dated 2014); Applied GenAI elective (May 2026)","https://www.amrita.edu/?p=537627 ; https://www.amrita.edu/?p=28848"),
("SRM Institute of Science and Technology","Tamil Nadu",11,65.26,25,15,10,10,"Centre for AI with NVIDIA DGX A100; AI collaborations with Techvantage AI and Blue Cloud (Dec 2026), counted as partial adoption","https://newsitepreview.srmist.edu.in/?p=147716 ; https://news.careers360.com/srmist-techvantage-ai-agentic-artificial-intelligence-education-applied-research-innovation-talent-development-academia-industry ; https://www.outlookbusiness.com/spotlight/news-wire/blue-cloud-and-srm-institute-of-science-and-technology-join-forces-to-send-indias-next-generation-of-engineers-into-the-ai-era-prepared-for-the-real-world"),
("Saveetha Institute of Medical and Technical Sciences","Tamil Nadu",13,65.04,0,0,0,10,"No AI evidence found for the deemed university. (A DGX H100 is reported by Saveetha Engineering College, a separate institution, so it is NOT counted.)","https://saveetha.ac.in/?p=18669"),
("Vellore Institute of Technology","Tamil Nadu",14,64.64,15,15,0,4,"Centre for AI Research (C-FAIR); deep learning server","https://vit.ac.in/centers/cfair ; https://crf.vit.ac.in/research/instrument/144"),
("Siksha 'O' Anusandhan","Odisha",15,63.14,0,0,0,10,"No qualifying AI evidence found",""),
("Kalinga Institute of Industrial Technology","Odisha",17,62.87,0,8,0,10,"Centre for AI research (CIRAI), described on its page as proposed","https://coir.kiit.ac.in/cirai"),
("Chandigarh University","Punjab",19,61.27,25,15,20,4,"AI Centre of Excellence with DGX A100; CU AI Mission (2026); IndiaAI Data Lab with Intel (Jun 2026)","https://www.cuchd.in/research/ai.php ; https://news.cuchd.in/2026/03/chandigarh-university-hosts-indias.html"),
("JSS Academy of Higher Education and Research","Karnataka",21,60.00,0,0,0,10,"Health-sciences university; not separately searched for AI evidence",""),
("Amity University","Uttar Pradesh",22,59.68,25,15,20,4,"Amity Centre for AI with DGX A100 supercomputing; 'AI for All' across disciplines","https://amity.edu/ACAI"),
("Symbiosis International","Maharashtra",24,59.16,0,15,0,10,"Symbiosis Artificial Intelligence Institute","https://www.tribuneindia.com/news/business/symbiosis-international-deemed-university-launches-indias-first-ai-focused-institute"),
("Koneru Lakshmaiah Education Foundation (KL)","Andhra Pradesh",26,58.87,0,8,20,4,"Agentic AI Campus with HCL GUVI (Oct 2026)",T+"indias-first-agentic-ai-campus-takes-shape-at-klh-hyderabad/3063035/"),
("Thapar Institute of Engineering and Technology","Punjab",26,58.87,25,15,20,4,"School of Advanced AI and Data Science with NVIDIA; 227-petaflop DGX data centre; aims for all graduates to be AI literate","https://gulfnews.com/business/corporate-news/thapar-institute-unveils-state-of-the-art-ai-data-center-with-nvidia-dgx-systems-1.1731930005528"),
("Kalasalingam Academy of Research and Education","Tamil Nadu",28,58.37,0,0,0,4,"No qualifying AI evidence found",""),
("SASTRA","Tamil Nadu",29,58.06,15,0,0,4,"GPU server and CUDA centre at School of Computing","https://soc.sastra.edu/index.php/infrastructure.html ; https://www.istem.gov.in/equipment-info/59852/SERVER"),
("Lovely Professional University","Punjab",31,57.77,0,0,10,4,"Self-described AI-enabled campus; 15 student AI projects at India AI Impact Summit 2026","https://www.tribuneindia.com/news/business/lovely-professional-university-strengthens-indias-ai-vision-with-15-student-innovations-at-india-ai-impact-summit-2026/"),
("Dr. D. Y. Patil Vidyapeeth, Pune","Maharashtra",41,54.90,0,0,0,10,"Not separately searched for AI evidence",""),
("UPES","Uttarakhand",45,54.44,25,15,20,4,"AI Centre of Excellence with DGX H100 (16 GPUs); plan to embed AI in university operations","https://www.ciol.com/news/upes-inaugurates-coe-for-ai-to-drive-innovation-and-research-excellence-8976282"),
("Jamia Hamdard","Delhi",47,54.10,0,0,0,10,"Not separately searched for AI evidence",""),
("Graphic Era","Uttarakhand",48,53.92,25,15,20,4,"AI Centre of Excellence with DGX B200; 'Generative AI Ready Campus' with AWS","https://ddindia.co.in/2025/09/uttarakhand-gets-first-nvidia-powered-ai-hpc-facility-at-graphic-era-university/ ; https://www.policyedge.in/p/ai-centre-of-excellence-inaugurated"),
("Datta Meghe Institute of Higher Education and Research","Maharashtra",49,53.91,0,0,0,10,"Health-sciences focus; not separately searched for AI evidence",""),
("NMIMS","Maharashtra",52,52.54,0,0,0,4,"Not separately searched for AI evidence",""),
("Sathyabama Institute of Science and Technology","Tamil Nadu",53,52.53,0,0,0,4,"No qualifying AI evidence found",""),
("Shiv Nadar","Uttar Pradesh",57,52.18,15,0,0,4,"'Magus' high-performance computing cluster, used for AI among other research (2023)","https://snu.edu.in/news/university-deploys-magus-high-performance-computing-cluster/"),
("Manipal University Jaipur","Rajasthan",58,51.57,0,0,0,4,"No qualifying AI evidence found",""),
("Vignan's Foundation","Andhra Pradesh",70,50.06,0,8,0,4,"Google AI Lab","https://www.deccanchronicle.com/southern-states/andhra-pradesh/aps-first-google-ai-lab-inaugurated-in-guntur-1961173"),
("Chitkara University","Punjab",78,49.32,0,15,20,4,"Agentic AI Campus with Google Cloud (Jun 2026); ChAISE AI education studio","https://www.chitkara.edu.in/?p=88949 ; https://www.chitkara.edu.in/?p=88966"),
]

def score(d):
    return 30*(d[3]-47)/(69.25-47) + sum(d[4:8])

top = sorted(DATA, key=score, reverse=True)[:25]
rest = sorted(DATA, key=score, reverse=True)[25:]
bold, white = Font(name="Arial", bold=True), Font(name="Arial", bold=True, color="FFFFFF")
wrap = Alignment(wrap_text=True, vertical="top")

def sheet(ws, widths):
    for row in ws.iter_rows():
        for c in row:
            if not c.font.bold: c.font = Font(name="Arial", color=c.font.color)
            c.alignment = wrap
    for c in ws[1]:
        c.font, c.fill = white, PatternFill("solid", fgColor="1F3A5F")
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65+i)].width = w
    ws.freeze_panes = "C2"

wb = Workbook(); ws = wb.active; ws.title = "Scores"
ws.append(["Rank","University","State","NIRF 2025 university rank","NIRF 2025 score","Academic (30)","AI compute (25)","AI centre (15)","Campus AI adoption (20)","Sensitive data (10)","Total (100)","Evidence","Sources"])
for i, d in enumerate(top, start=2):
    ws.append([f"=RANK(K{i},$K$2:$K$26)", d[0], d[1], d[2], d[3], f"=ROUND(Rubric!$B$2*(E{i}-Rubric!$B$9)/(Rubric!$B$10-Rubric!$B$9),1)",
               d[4], d[5], d[6], d[7], f"=SUM(F{i}:J{i})", d[8], (d[9] + " ; " if d[9] else "") + NIRF_SRC])
    for col in "DEGHIJ": ws[f"{col}{i}"].font = Font(name="Arial", color="0000FF")
    ws[f"E{i}"].number_format = "0.00"
sheet(ws, [7,36,16,12,10,11,11,10,13,11,9,60,70])

r = wb.create_sheet("Rubric")
for row in [["Feature","Points","Why it matters for an AI-enabled campus","How points were given"],
 ["Academic strength",30,"Stronger institutions can absorb and use new technology; NIRF is the government's public ranking","Scaled from NIRF 2025 university score"],
 ["AI compute",25,"Hardware already on campus means AI can run locally","25 data-centre GPUs (DGX/H100); 15 smaller GPU server or HPC cluster; 0 none found"],
 ["AI centre or school",15,"A named team that can own the project","15 named AI centre/school; 8 vendor lab or proposed centre; 0 none found"],
 ["Campus AI adoption",20,"Leadership has already committed to using AI beyond one department","20 announced university-wide programme; 10 partial or self-described; 0 none found"],
 ["Sensitive data",10,"Patient and student records are the strongest case for on-device AI","10 has medical/health teaching; 4 student records only"],
 [], ["Score floor (NIRF)",None], ["NIRF score that earns 0",47], ["NIRF score that earns full points",69.25]]:
    r.append(row)
r["A8"], r["A9"], r["A10"] = "Settings for academic scaling", "NIRF score that earns 0", "NIRF score that earns full points"
sheet(r, [32,10,70,75])

n = wb.create_sheet("Read me")
for row in [["Notes and limits"],
 ["Candidates: private and private-deemed universities taken from the NIRF 2025 university top 100. Colleges and universities outside that list are not scored."],
 ["'None found' means a short web search on 28 Dec 2026 did not show it. It does NOT mean the university lacks it."],
 ["Most AI claims are university announcements or press releases and have not been independently audited."],
 ["NIRF numbers come from a third-party copy of the official list (two such copies agreed); nirfindia.org would not open here. Check the top five against it."],
 ["The medical/health flag (column J) is from general knowledge, not checked one by one."],
 ["Watch list, outside the NIRF university top 100 but with large public AI investment: Galgotias University, NIIT University, BML Munjal University, Dayananda Sagar University."],
 ["Scored but below the top 25: " + ", ".join(d[0] for d in rest)],
 ["Blue numbers on 'Scores' are inputs; change them and totals recalculate. Row order does not re-sort, the Rank column updates."]]:
    n.append(row)
sheet(n, [130])
out = Path(__file__).with_name("university_scores.xlsx")
wb.save(out)
for d in top[:10]: print(round(score(d),1), d[0])
print("cut:", [d[0] for d in rest])
