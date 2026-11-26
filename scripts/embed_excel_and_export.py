import os
import time
import win32com.client

SCRATCH = r"C:\Users\anand\.gemini\antigravity\brain\2328b7e2-dd46-4fc8-a0c1-513f057e9bc6\scratch"
RAW_PPTX = os.path.join(SCRATCH, "draft_deck.pptx")
XLSX_PATH = os.path.join(SCRATCH, "CoatingTwin_Validation_and_ROI_Model.xlsx")
FINAL_PPTX = r"C:\Users\anand\Downloads\Asian_Paints_Alchemy_2026_CaseStudy4_somil_jain2024_v2.pptx"
EXPORT_DIR = os.path.join(SCRATCH, "slide_previews")
os.makedirs(EXPORT_DIR, exist_ok=True)

# Clean old previews
for f in os.listdir(EXPORT_DIR):
    os.remove(os.path.join(EXPORT_DIR, f))

ppt_app = win32com.client.Dispatch("PowerPoint.Application")
ppt_app.Visible = True
try:
    pres = ppt_app.Presentations.Open(RAW_PPTX, WithWindow=True)
    slide5 = pres.Slides(5)

    # Embed real Excel workbook as OLE object inside Slide 5's gold card (x: 7.98..12.88, y: 3.84..6.60)
    # Place nicely centered below the description text (y ~ 5.15..6.45)
    ole = slide5.Shapes.AddOLEObject(
        Left=int(9.60 * 72),
        Top=int(4.98 * 72),
        Width=int(1.95 * 72),
        Height=int(1.22 * 72),
        FileName=XLSX_PATH,
        Link=False,
        DisplayAsIcon=True,
        IconFileName=r"C:\Program Files\Microsoft Office\Root\Office16\EXCEL.EXE",
        IconIndex=0,
        IconLabel="PoC_Model.xlsx",
    )
    print("Embedded OLE object:", ole.Name, ole.OLEFormat.ProgID)

    pres.SaveAs(FINAL_PPTX)
    time.sleep(1.0)
    pres.Export(EXPORT_DIR, "PNG", 1920, 1080)
    pres.Close()
finally:
    ppt_app.Quit()

print("Final PPTX saved to:", FINAL_PPTX)
print("Exported slide PNGs:", sorted(os.listdir(EXPORT_DIR)))
