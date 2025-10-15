from app.services.drozer import run_drozer_analysis  as dynamic_analysis
from app.services.filter4 import parse_drozer_report as summarize_mobsf_report
from  app.services.osint_analysis import analyze as osint_analysis
from app.services.filter import filter_malicious_only
from app.services.filter import filter_malicious_only
from app.services.filter import filter_malicious_only
from app.services.static_analysis import analyze as static_analysis
from app.services.filter2 import summarize_mobsf_report  
from app.services.filter3 import safety_summary
from app.database import reports
async def run_analysis(task_id: str, apk_path: str):
    dynamic_result = dynamic_analysis(apk_path)
    dynamic_result2 = summarize_mobsf_report(dynamic_result)
    static_result1 = static_analysis(apk_path)
   
    osint_result = osint_analysis(apk_path)
    if osint_result is not None:
        osint_result2 = safety_summary(osint_result)
    else:
        osint_result2 = {}


    final_report = {
        "task_id": task_id,
        "status": "completed",
        "static": static_result1,
        "dynamic": dynamic_result2,
        "osint": osint_result2
     }
    await reports.insert_one(final_report)
    return final_report