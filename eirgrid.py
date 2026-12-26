import requests

eirgrid_address = "https://www.smartgriddashboard.com/api/chart/"


def get_rows(range_name, first_day, last_day):
    # eirgrid wants dates like 26-Dec-2026
    question = {
        "region": "ROI",
        "chartType": "wind",
        "dateRange": range_name,
        "dateFrom": first_day.strftime("%d-%b-%Y"),
        "dateTo": last_day.strftime("%d-%b-%Y"),
        "areas": "windactual,windforecast",
    }
    answer = requests.get(eirgrid_address, params=question, timeout=60)
    answer.raise_for_status()
    return answer.json()["Rows"]
