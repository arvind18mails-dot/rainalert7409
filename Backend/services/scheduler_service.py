import schedule as scheduler
import threading
import time

from scheduler import check_weather


# Prevent duplicate scheduler threads
_scheduler_thread = None
_scheduler_lock = threading.Lock()


def run_scheduler():

    print("\n" + "=" * 55)
    print("          🌦️ RAINALERT SCHEDULER")
    print("=" * 55)

    # First weather check immediately
    print("🔍 Starting initial weather monitoring...")

    check_weather()

    # Schedule the next check after one hour
    scheduler.every(1).hours.do(check_weather)

    print("\n✅ Initial weather check completed.")
    print("🕒 Next weather check: After 1 hour")
    print("=" * 55)

    # Keep scheduler running
    while True:

        scheduler.run_pending()

        time.sleep(60)


def start_scheduler():

    global _scheduler_thread

    with _scheduler_lock:

        if (
            _scheduler_thread is not None
            and _scheduler_thread.is_alive()
        ):
            print("ℹ️ RainAlert scheduler is already running.")
            return

        _scheduler_thread = threading.Thread(
            target=run_scheduler,
            daemon=True,
            name="RainAlertScheduler"
        )

        _scheduler_thread.start()

        print("✅ RainAlert background scheduler started.")