import pandas as pd
from datetime import datetime, timedelta
import ipywidgets as widgets
from IPython.display import display, clear_output

# 데이터 관리 클래스
class AssignmentManager:
    def __init__(self):
        self.items = []

    def add(self, subject, task, dt):
        self.items.append({
            'subject': subject,
            'task': task,
            'deadline': dt,
            'status': '미제출'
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

manager = AssignmentManager()

sub_w = widgets.Text(description="과목명:", value="알고리즘")
tsk_w = widgets.Text(description="과제명:", value="정렬 구현")

now = datetime.now()

mon_w = widgets.Dropdown(options=list(range(1, 13)), value=now.month, description="월")
day_w = widgets.Dropdown(options=list(range(1, 32)), value=now.day, description="일")
hour_w = widgets.Dropdown(options=list(range(24)), value=23, description="시")

min_w = widgets.Dropdown(options=[0, 30], value=0, description="분")

selection_html = widgets.HTML()

def update_selection(change=None):
    try:
        dt = datetime(now.year, mon_w.value, day_w.value, hour_w.value, min_w.value)
        selection_html.value = f"""
        <div style="padding:10px;border:1px solid #ddd;border-radius:5px;background:#f8f9fa;">
            <b>선택된 마감시간</b><br>
            {dt.strftime('%m월 %d일 %H시 %M분')}
        </div>
        """
    except ValueError:
        selection_html.value = "<div style='color:red'>❗ 존재하지 않는 날짜입니다.</div>"

for w in [mon_w, day_w, hour_w, min_w]:
    w.observe(update_selection, names='value')

out = widgets.Output()

def refresh_table():
    with out:
        clear_output()

        if len(manager.items) == 0:
            print("등록된 과제가 없습니다.")
            return

        rows = []

        for idx, item in enumerate(manager.items):

            status_dd = widgets.Dropdown(
                options=["미제출", "제출완료"],
                value=item["status"],
                description="",
                layout=widgets.Layout(width="130px")
            )

            def update_status(change, index=idx):
                manager.items[index]["status"] = change["new"]
                refresh_table()

            status_dd.observe(update_status, names="value")

            alarm = manager.get_status(item["deadline"])

            if item["status"] == "제출완료":
                display_text = f"""
                <div style="width:550px;color:green;font-weight:bold;">
                <b>{item['subject']}</b> |
                {item['task']} |
                ✅ 제출완료
                </div>
                """
            else:
                display_text = f"""
                <div style="width:550px">
                <b>{item['subject']}</b> |
                {item['task']} |
                {item['deadline'].strftime('%m-%d %H:%M')} |
                {alarm}
                </div>
                """

            rows.append(
                widgets.HBox([
                    widgets.HTML(display_text),
                    status_dd
                ])
            )

        total = len(manager.items)
        submitted = sum(1 for x in manager.items if x["status"] == "제출완료")
        rate = round(submitted / total * 100, 1)

        display(widgets.HTML(f"<h4>제출 현황 : {submitted}/{total} ({rate}%)</h4>"))
        display(widgets.VBox(rows))

btn = widgets.Button(description="과제 등록", button_style='success', icon='check')

def on_click(b):
    try:
        dt = datetime(
            datetime.now().year,
            mon_w.value,
            day_w.value,
            hour_w.value,
            min_w.value
        )

        manager.add(sub_w.value, tsk_w.value, dt)
        refresh_table()

    except ValueError:
        with out:
            clear_output()
            print("존재하지 않는 날짜입니다.")

btn.on_click(on_click)

update_selection()

ui = widgets.VBox([
    sub_w,
    tsk_w,
    widgets.HTML("<h4>마감 시간 선택</h4>"),
    widgets.HBox([mon_w, day_w, hour_w, min_w]),
    selection_html,
    btn,
    out
])

display(ui)
