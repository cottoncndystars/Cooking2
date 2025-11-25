import streamlit as st
import pandas as pd
import json
import os
import time
import calendar
from datetime import datetime, timedelta, date
import plotly.express as px

# --- CONFIGURATION ---
DATA_FILE = "dashboard_data.json"
st.set_page_config(page_title="Director's OS", page_icon="♟️", layout="wide")

# --- AUTHENTICATION ---
USER_ID = "CottonCandyStars"
PASSWORD = "AIdomination"

# --- CUSTOM CSS (SCORCHED EARTH DARK MODE) ---
st.markdown("""
    <style>
    /* --- GLOBAL FONTS & BASE COLOR --- */
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=Source+Sans+Pro:wght@400;600&display=swap');

    .stApp {
        background-color: #0a192f !important; /* The deepest navy base */
    }

    /* --- TYPOGRAPHY --- */
    h1, h2, h3, h4 {
        font-family: 'Playfair Display', serif !important;
        color: #bd93f9 !important; /* Royal Purple */
    }
    
    html, body, [class*="css"], div, label, p, span, button, .stMarkdown {
        font-family: 'Source Sans Pro', sans-serif;
        color: #e6f1ff !important; /* High Contrast White */
        font-size: 16px;
    }

    /* --- HIDE DEFAULT UI --- */
    header {visibility: hidden;} 
    .block-container { padding-top: 1rem !important; }
    
    /* --- SIDEBAR --- */
    [data-testid="stSidebar"] {
        background-color: #020c1b !important; 
        border-right: 1px solid #bd93f9;
    }

    /* --- INPUTS, TEXTAREAS, SELECTBOXES (DARK NAVY) --- */
    .stTextInput>div>div>input, 
    .stDateInput>div>div>input,
    .stSelectbox>div>div>div, 
    textarea,
    .stForm {
        background-color: #112240 !important; /* Slightly lighter navy for inputs */
        color: #e6f1ff !important;
        border: 1px solid #bd93f9 !important; /* Purple Border */
        border-radius: 5px;
    }
    
    /* Dropdown Menu Options */
    ul[data-baseweb="menu"] { background-color: #0a192f !important; }
    li[data-baseweb="option"] { color: #e6f1ff !important; background-color: #0a192f !important; }
    li[data-baseweb="option"]:hover { background-color: #bd93f9 !important; color: #0a192f !important; }

    /* --- BUTTONS --- */
    button[kind="primary"] {
        background-color: #bd93f9 !important;
        color: #0a192f !important;
        border: none !important;
    }
    button[kind="secondary"] {
        border: 1px solid #64ffda !important;
        color: #64ffda !important;
        background-color: transparent !important;
    }
    button[kind="secondary"]:hover {
        background-color: rgba(100, 255, 218, 0.1) !important;
    }

    /* --- EXPANDERS (THE FINAL WHITE BOX KILLER) --- */
    /* Force the container and header to be dark */
    [data-testid="stExpander"] {
        background-color: transparent !important;
        border: none !important;
    }
    .streamlit-expanderHeader, details > summary {
        background-color: #112240 !important; /* Dark Navy */
        border: 1px solid #bd93f9 !important;
        color: #bd93f9 !important; /* Purple Text for Header */
        border-radius: 5px;
    }
    /* Ensure the arrow icon is purple */
    details > summary svg {
        fill: #bd93f9 !important;
    }
    
    /* --- POPOVER (EDIT MENU) --- */
    [data-testid="stPopoverBody"] {
        background-color: #0a192f !important;
        border: 1px solid #64ffda !important;
    }
    
    /* --- DATAFRAME/TABLES (LIBRARY) --- */
    [data-testid="stDataFrame"] {
        background-color: #112240 !important;
        border: 1px solid #bd93f9;
    }
    [data-testid="stDataFrame"] * {
        background-color: transparent !important;
        color: #e6f1ff !important;
    }

    /* --- CHECKBOXES --- */
    .stCheckbox > label > div[data-testid="stMarkdownContainer"] > p {
        color: #e6f1ff !important;
    }
    </style>
    """, unsafe_allow_html=True)

# --- DATA FUNCTIONS ---
def load_data():
    default_structure = {
        "water_count": 0,
        "habits": [
            {"name": "Daily Run", "streak": 0, "last_done": ""},
            {"name": "BrainStellar Puzzle", "streak": 0, "last_done": ""},
            {"name": "Read Finshots", "streak": 0, "last_done": ""}
        ],
        "tasks": {
            "Immediate (Nov 21-25)": [
                {"task": "Rehearse for Play", "done": False, "tag": "Art", "date": None},
                {"task": "Send Emails to Profs", "done": False, "tag": "Fellowship", "date": None}
            ],
            "Exam Grind (Nov 29 - Dec 12)": [
                {"task": "Study for Finals", "done": False, "tag": "Academics", "date": None}
            ],
            "Sudhar Jao Break (Dec 24 - Jan 4)": [
                {"task": "Watch 'The Big Short'", "done": False, "tag": "Finance", "date": None}
            ],
            "Sem 2 Grind (Jan onwards)": [
                {"task": "LeetCode 1 Problem/Day", "done": False, "tag": "Coding", "date": None}
            ]
        },
        "resources": [
            {"Name": "BrainStellar (Puzzles)", "Type": "Quant", "Link": "https://brainstellar.com/", "Status": "Not Started"},
            {"Name": "Zerodha Varsity", "Type": "Finance", "Link": "https://zerodha.com/varsity/", "Status": "Reading"},
            {"Name": "NeetCode.io (DSA)", "Type": "Coding", "Link": "https://neetcode.io/roadmap", "Status": "Not Started"},
            {"Name": "StatQuest (Josh Starmer)", "Type": "Quant/ML", "Link": "YouTube", "Status": "Not Started"},
            {"Name": "Aswath Damodaran (Valuation)", "Type": "Finance", "Link": "YouTube", "Status": "Not Started"},
            {"Name": "YC Startup School", "Type": "Fellowship", "Link": "https://www.startupschool.org/", "Status": "Not Started"},
            {"Name": "Paul Graham Essays", "Type": "Fellowship", "Link": "http://www.paulgraham.com/articles.html", "Status": "Reading"},
            {"Name": "Andrew Ng ML Course", "Type": "AI", "Link": "Coursera", "Status": "Plan for April"}
        ],
        "notes_list": [{"title": "Welcome", "content": "Archives initialized."}]
    }
    
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w') as f:
            json.dump(default_structure, f)
            
    with open(DATA_FILE, 'r') as f:
        data = json.load(f)
        if "habits" not in data: data["habits"] = default_structure["habits"]
        return data

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f)

# --- SCREENS ---

def login_screen():
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        st.markdown("<br><br>", unsafe_allow_html=True)
        st.markdown("<h1 style='text-align: center; font-size: 60px;'>♟️</h1>", unsafe_allow_html=True)
        st.markdown("<h2 style='text-align: center;'>Director's Archive</h2>", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)
        
        uid = st.text_input("Identity", placeholder="Username")
        pwd = st.text_input("Key", type="password", placeholder="Password")
        
        if st.button("Enter Vault", use_container_width=True):
            if uid == USER_ID and pwd == PASSWORD:
                st.session_state['login_stage'] = 'granted'
                st.rerun()
            else:
                st.session_state['login_stage'] = 'denied'
                st.rerun()

def access_granted_screen():
    st.markdown("""
        <style> .stApp { background-color: #000000 !important; } </style>
        <div style='display: flex; justify-content: center; align-items: center; height: 80vh; flex-direction: column; color: #64ffda; font-family: "Courier New", Courier, monospace;'>
            <h1 style='font-size: 60px; color: #64ffda !important; text-shadow: 0 0 10px #64ffda;'>ACCESS GRANTED</h1>
            <p>Welcome back, Director.</p>
        </div>
    """, unsafe_allow_html=True)
    time.sleep(1.5)
    st.session_state['login_stage'] = 'dashboard'
    st.rerun()

def access_denied_screen():
    st.markdown("""
        <style> .stApp { background-color: #000000 !important; } </style>
        <div style='display: flex; justify-content: center; align-items: center; height: 80vh; color: #ff4b4b; font-family: "Courier New", Courier, monospace;'>
            <h1 style='font-size: 60px; color: #ff4b4b !important; text-shadow: 0 0 10px #ff4b4b;'>ACCESS DENIED</h1>
        </div>
    """, unsafe_allow_html=True)
    if st.button("Retry"):
        st.session_state['login_stage'] = 'login'
        st.rerun()

# --- MAIN DASHBOARD ---
def dashboard_app():
    data = load_data()
    today_str = str(date.today())
    
    # --- SIDEBAR ---
    with st.sidebar:
        st.markdown("### Daily Protocol")
        for habit in data["habits"]:
            with st.container():
                c1, c2 = st.columns([3, 1])
                is_done_today = (habit["last_done"] == today_str)
                checked = c1.checkbox(habit["name"], value=is_done_today, key=f"h_{habit['name']}")
                c2.write(f"🔥 {habit['streak']}")
                if checked and not is_done_today:
                    yesterday = str(date.today() - timedelta(days=1))
                    if habit["last_done"] == yesterday: habit["streak"] += 1
                    elif habit["last_done"] != today_str: habit["streak"] = 1
                    habit["last_done"] = today_str
                    save_data(data); st.rerun()
                elif not checked and is_done_today:
                    habit["last_done"] = ""; save_data(data); st.rerun()
        
        with st.expander("Add Habit"):
            with st.form("new_habit_form"):
                new_habit = st.text_input("Name")
                if st.form_submit_button("Add"):
                    if new_habit:
                        data["habits"].append({"name": new_habit, "streak": 0, "last_done": ""})
                        save_data(data); st.rerun()

        st.markdown("---")
        st.markdown("### Vitality")
        c1, c2, c3 = st.columns([1, 2, 1])
        if c1.button("➖"): 
            data["water_count"] = max(0, data["water_count"] - 1); save_data(data); st.rerun()
        c2.markdown(f"<h2 style='text-align: center; margin:0; color: #64ffda !important;'>{data['water_count']}</h2>", unsafe_allow_html=True)
        if c3.button("➕"):
            data["water_count"] += 1; save_data(data); st.rerun()
            
        st.markdown("---")
        if st.button("Seal Archives", use_container_width=True):
            st.session_state['login_stage'] = 'login'; st.rerun()

    # --- TABS ---
    st.markdown("<h1 style='font-size: 3rem;'>The Grand Plan</h1>", unsafe_allow_html=True)
    tab_tasks, tab_cal, tab_anl, tab_res, tab_notes = st.tabs(["To-Do", "Calendar", "Analytics", "Library", "Notes"])

    # --- TAB 1: TASKS ---
    with tab_tasks:
        st.markdown("### Operations")
        tag_options = ["Academics", "Fellowship", "Finance", "Coding", "Health", "Art", "Personal", "Discipline", "General"]
        
        for phase, task_list in data["tasks"].items():
            with st.expander(f"{phase}", expanded=True):
                
                # --- ADD TASK FORM ---
                with st.form(key=f"form_{phase}"):
                    c1, c2, c3 = st.columns([3, 1.5, 1])
                    new_task = c1.text_input("Task", placeholder="New objective...")
                    new_tag = c2.selectbox("Tag", tag_options)
                    
                    # OPTIONAL DEADLINE LOGIC
                    use_date = st.checkbox("Set Deadline?", key=f"chk_{phase}")
                    new_date = None
                    if use_date:
                        new_date = st.date_input("Due", min_value=date.today())
                    
                    submitted = st.form_submit_button("Add Task", use_container_width=True)
                    
                    if submitted and new_task:
                        date_str = str(new_date) if use_date else None
                        task_list.append({"task": new_task, "done": False, "tag": new_tag, "date": date_str})
                        save_data(data)
                        st.rerun()

                st.markdown("---")

                # --- TASK LIST ---
                for i, item in enumerate(task_list):
                    col_chk, col_txt, col_tag, col_date, col_edit, col_del = st.columns([0.5, 3.5, 1, 1.5, 0.5, 0.5])
                    
                    is_done = col_chk.checkbox("", value=item["done"], key=f"chk_{phase}_{i}")
                    if is_done != item['done']:
                        item['done'] = is_done; save_data(data); st.rerun()

                    style = "color: #8892b0; text-decoration: line-through;" if item["done"] else "color: #e6f1ff;"
                    col_txt.markdown(f"<span style='{style} font-size: 16px;'>{item['task']}</span>", unsafe_allow_html=True)
                    col_tag.caption(f"{item.get('tag', 'Gen')}")
                    
                    # Show Date ONLY if it exists
                    if item.get("date"): col_date.caption(f"📅 {item['date']}")
                    else: col_date.caption("")

                    # --- EDIT POPUP ---
                    with col_edit.popover("✏️", use_container_width=True):
                        st.markdown("#### Edit Task")
                        e_task = st.text_input("Name", value=item['task'], key=f"e_n_{phase}_{i}")
                        
                        current_tag = item.get('tag', 'Personal')
                        try: tag_index = tag_options.index(current_tag)
                        except ValueError: tag_index = 0
                        e_tag = st.selectbox("Tag", tag_options, index=tag_index, key=f"e_t_{phase}_{i}")
                        
                        # Edit Date Logic
                        curr_d = None
                        if item.get("date"): curr_d = datetime.strptime(item["date"], "%Y-%m-%d").date()
                        e_date = st.date_input("Deadline", value=curr_d, key=f"e_d_{phase}_{i}")
                        
                        c_up, c_clear = st.columns(2)
                        if c_up.button("Update", key=f"up_{phase}_{i}"):
                            item['task'] = e_task
                            item['tag'] = e_tag
                            item['date'] = str(e_date)
                            save_data(data); st.rerun()
                        
                        if c_clear.button("Clear Date", key=f"clr_{phase}_{i}"):
                             item['date'] = None
                             save_data(data); st.rerun()

                    if col_del.button("🗑️", key=f"del_{phase}_{i}"):
                        task_list.pop(i); save_data(data); st.rerun()

    # --- TAB 2: CALENDAR ---
    with tab_cal:
        st.markdown("### Agenda")
        all_deadlines = {}
        for t_list in data["tasks"].values():
            for t in t_list:
                if not t["done"] and t.get("date"):
                    d_str = t["date"]
                    if d_str not in all_deadlines: all_deadlines[d_str] = []
                    all_deadlines[d_str].append(t["task"])
        
        cal = calendar.Calendar()
        curr_year = datetime.now().year
        curr_month = datetime.now().month
        weeks = cal.monthdayscalendar(curr_year, curr_month)
        days_header = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        
        cols = st.columns(7)
        for idx, d in enumerate(days_header): cols[idx].markdown(f"**{d}**")
        
        today_str = str(date.today())
        for week in weeks:
            cols = st.columns(7)
            for idx, day in enumerate(week):
                if day == 0: cols[idx].write("")
                else:
                    d_str = f"{curr_year}-{curr_month:02d}-{day:02d}"
                    tasks_for_day = all_deadlines.get(d_str, [])
                    border_color = "#64ffda" if d_str == today_str else "#233554"
                    if tasks_for_day: border_color = "#bd93f9"
                    task_dots = "🟣" * len(tasks_for_day)
                    cols[idx].markdown(f"""
                        <div style="height: 80px; background-color: #112240; border: 1px solid {border_color}; border-radius: 5px; padding: 5px; margin-bottom: 5px;">
                            <div style="text-align: right; font-size: 12px; color: #e6f1ff;">{day}</div>
                            <div style="font-size: 8px; text-align: center; margin-top: 5px;">{task_dots}</div>
                        </div>
                    """, unsafe_allow_html=True)

    # --- TAB 3: ANALYTICS ---
    with tab_anl:
        st.markdown("### Mastery Levels")
        all_tasks = [t for t_list in data["tasks"].values() for t in t_list]
        if all_tasks:
            tag_stats = {tag: {"total": 0, "done": 0} for tag in tag_options}
            for t in all_tasks:
                tag = t.get("tag", "Personal")
                if tag not in tag_stats: tag_stats[tag] = {"total":0, "done":0}
                tag_stats[tag]["total"] += 1
                if t["done"]: tag_stats[tag]["done"] += 1
            
            cols = st.columns(2)
            idx = 0
            for tag, stats in tag_stats.items():
                if stats["total"] > 0:
                    progress = stats["done"] / stats["total"]
                    with cols[idx % 2]:
                        st.markdown(f"**{tag}** ({int(progress*100)}%)")
                        st.progress(progress)
                    idx += 1

    # --- TAB 4: LIBRARY ---
    with tab_res:
        st.markdown("### Knowledge Base")
        df_res = pd.DataFrame(data["resources"])
        edited_df = st.data_editor(df_res, num_rows="dynamic", use_container_width=True)
        if edited_df.to_dict('records') != data["resources"]:
            data["resources"] = edited_df.to_dict('records'); save_data(data)

    # --- TAB 5: NOTES ---
    with tab_notes:
        st.markdown("### Archives")
        note_titles = ["➕ Create New Entry"] + [n["title"] for n in data["notes_list"]]
        choice = st.selectbox("Select Manuscript", note_titles)
        
        if choice == "➕ Create New Entry":
            with st.form("new_note"):
                title = st.text_input("Title")
                content = st.text_area("Content", height=300)
                if st.form_submit_button("Save"):
                    data["notes_list"].append({"title": title, "content": content})
                    save_data(data); st.success("Saved."); st.rerun()
        else:
            curr = next((n for n in data["notes_list"] if n["title"] == choice), None)
            if curr:
                with st.form("edit_note"):
                    new_content = st.text_area("Edit", value=curr["content"], height=400)
                    c1, c2 = st.columns([1, 6])
                    if c1.form_submit_button("💾 Save"):
                        curr["content"] = new_content; save_data(data); st.success("Updated."); st.rerun()
                    
                if st.button("🗑️ Burn Manuscript"):
                    data["notes_list"].remove(curr); save_data(data); st.rerun()

# --- EXECUTION ---
if 'login_stage' not in st.session_state: st.session_state['login_stage'] = 'login'

if st.session_state['login_stage'] == 'login': login_screen()
elif st.session_state['login_stage'] == 'granted': access_granted_screen()
elif st.session_state['login_stage'] == 'denied': access_denied_screen()
elif st.session_state['login_stage'] == 'dashboard': dashboard_app()