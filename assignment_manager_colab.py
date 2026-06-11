# assignment_manager_colab.py
# 셀 1, 셀 2 내용을 하나의 파일로 합친 버전

import pandas as pd
from datetime import datetime, timedelta
import ipywidgets as widgets
from IPython.display import display, clear_output

class AssignmentManager:
    def __init__(self):
        self.items = []

    def add(self, subject, task, dt):
        self.items.append({
            "subject": subject,
            "task": task,
            "deadline": dt,
            "status": "미제출"
        })

    def get_status(self, dl):
        now = datetime.now()
        diff = dl - now

        if diff.total_seconds() < 0:
            return "❌ 마감됨"
        elif diff <= timedelta(minutes=5):
            return "🚨 마감 직전!"
        elif diff <= timedelta(hours=3):
            return "⏰ 3시간 전!"
        elif diff <= timedelta(days=1):
            return "⚠️ 하루 전!"
        elif diff <= timedelta(days=3):
            return "🔔 3일 전"
        else:
            return "📅 여유 있음"

    def get_dataframe(self):
        if not self.items:
            return pd.DataFrame(columns=["과목", "과제명", "마감일시", "상태"])
        
        data = []
        for item in self.items:
            data.append({
                "과목": item["subject"],
                "과제명": item["task"],
                "마감일시": item["deadline"].strftime("%m/%d %H:%M"),
                "상태": self.get_status(item["deadline"])
            })
        return pd.DataFrame(data)

    def to_csv(self, filename="assignments.csv"):
        df = self.get_dataframe()
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        return f"✅ '{filename}'에 저장되었습니다!"

manager = AssignmentManager()

sub_w = widgets.Text(description="과목명")
tsk_w = widgets.Text(description="과제명")

now = datetime.now()

mon_w = widgets.Dropdown(options=list(range(1,13)), value=now.month, description="월")
day_w = widgets.Dropdown(options=list(range(1,32)), value=now.day, description="일")
hour_w = widgets.Dropdown(options=list(range(24)), value=23, description="시")
min_w = widgets.Dropdown(options=list(range(0,60,5)), value=55, description="분")

selection_html = widgets.HTML()
out = widgets.Output()

def update_selection(change=None):
    try:
        dt = datetime(now.year, mon_w.value, day_w.value, hour_w.value, min_w.value)
        selection_html.value = f"<b>선택된 시간:</b> {dt.strftime('%m월 %d일 %H시 %M분')}"
    except:
        selection_html.value = "<span style='color:red'>잘못된 날짜</span>"

for w in [mon_w, day_w, hour_w, min_w]:
    w.observe(update_selection, names="value")

def refresh_table():
    with out:
        clear_output()
        df = manager.get_dataframe()
        if df.empty:
            print("📭 등록된 과제가 없습니다.")
        else:
            display(df.to_html(escape=False, index=False), raw=True)

btn = widgets.Button(description="과제 등록", button_style="success")
save_btn = widgets.Button(description="CSV 저장", button_style="warning")

def on_click(b):
    if not sub_w.value or not tsk_w.value:
        with out:
            clear_output()
            print("⚠️ 과목명과 과제명을 입력하세요!")
        return
    
    dt = datetime(datetime.now().year, mon_w.value, day_w.value, hour_w.value, min_w.value)
    manager.add(sub_w.value, tsk_w.value, dt)
    
    # 입력 필드 초기화
    sub_w.value = ""
    tsk_w.value = ""
    
    refresh_table()

def on_save_click(b):
    if manager.items:
        msg = manager.to_csv()
        with out:
            clear_output()
            print(msg)
            refresh_table()
    else:
        with out:
            clear_output()
            print("⚠️ 저장할 과제가 없습니다.")

btn.on_click(on_click)
save_btn.on_click(on_save_click)

left_panel = widgets.VBox([
    widgets.HTML("<h2>📥 과제 등록</h2>"),
    sub_w, tsk_w,
    widgets.HBox([mon_w, day_w, hour_w, min_w]),
    selection_html,
    widgets.HBox([btn, save_btn])
])

right_panel = widgets.VBox([
    widgets.HTML("<h2>📋 과제 현황</h2>"),
    out
])

display(widgets.HBox([left_panel, right_panel]))
update_selection()
refresh_table()
