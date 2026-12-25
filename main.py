import threading
import time
import streamlit as st
import schedule
from win11toast import notify

st.set_page_config(page_title="Christmas Timer")
st.title("Christmas Timer 🎄")


@st.cache_resource
def start_scheduler_thread():
    stop_event = threading.Event()

    def runner():
        while not stop_event.is_set():
            schedule.run_pending()
            time.sleep(1)

    thread = threading.Thread(target=runner, daemon=True)
    thread.start()
    return stop_event


start_scheduler_thread()

water_interval_raw = st.text_input(
    "Enter your interval for drinking water (minutes)",
    value="60",
)
enter_remember = st.time_input("Enter the time you want to remind")
text_remaind = st.text_input("Enter your text to remind", value="Take a stretch break!")
set_btn = st.button("Set timer")


def send_water_toast():
    notify("🎄 Time to drink water!", "Stay hydrated.")


def send_reminder_toast(message: str):
    notify("🎅 Christmas Reminder", message or "Reminder!")


if set_btn:
    try:
        interval_min = float(water_interval_raw.strip())
        if interval_min <= 0:
            raise ValueError
    except ValueError:
        st.error("Please enter a positive number for the water interval (in minutes).")
    else:
        schedule.clear()
        schedule.every(interval_min).minutes.do(send_water_toast)

        reminder_str = enter_remember.strftime("%H:%M")
        schedule.every().day.at(reminder_str).do(
            send_reminder_toast, message=text_remaind
        )

        st.success(
            f"Scheduled water every {interval_min:g} min and daily reminder at {reminder_str}."
        )