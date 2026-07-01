#!/usr/bin/env python3
import getpass
import json
import math
import multiprocessing
import os
import socket
import subprocess
import sys
import time
from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.firefox.service import Service

# Forced absolute storage path inside your isolated container user directory
STATE_FILE = "/home/snowy/catbot_state.json"
LOG_FILE = "/home/snowy/catbot.log"


# ---------------------------
# STATE FILE FUNCTIONS
# ---------------------------
def load_state():
    """Loads the state file. Returns None if it doesn't exist or is invalid."""
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r") as f:
                print("🔄 Found state file. Attempting recovery...")
                return json.load(f)
        except json.JSONDecodeError:
            print("⚠️ State file was corrupted. Starting fresh.")
    return None


def save_state(state_dict):
    """Saves current global variables to the state file securely inside the container."""
    state_dict["last_seen_timestamp"] = time.time()
    try:
        with open(STATE_FILE, "w") as f:
            json.dump(state_dict, f, indent=4)
            f.flush()
    except PermissionError:
        print(
            f"❌ Permission Denied! Cannot write to {STATE_FILE} inside sandbox container."
        )
    except Exception as e:
        print(f"⚠️ Failed to save state file: {e}")


# Load existing state early to check for previous run data
saved_state = load_state()


# ---------------------------
# HELPERS
# ---------------------------
def f8(x):
    return float(f"{x:.8f}")


# ---------------------------
# PROCESS INITIALIZATION / REFRESH FUNCTION
# ---------------------------
def initialize_bot_process(driver, someone, logmein, mecode, keep_old_data=False):
    """Handles browser loading, logging in, and setting up variables (either fresh or keeping old progress)."""
    global origiun, fox, bear, kitty, chance, mookie, kool, sevens, eights, fart
    global scratchPad, litterbox, mymat, matworking, mile, lastLeap, blue

    print("\n🌐 Page loading, please wait...")
    driver.get("https://just-dice.com")
    time.sleep(15)
    print("✅ Page loaded successfully!")

    try:
        popup = driver.find_element(
            By.CSS_SELECTOR, "a.fancybox-item.fancybox-close"
        )
        popup.click()
    except NoSuchElementException:
        pass

    time.sleep(2)
    driver.find_element(By.LINK_TEXT, "Account").click()
    time.sleep(3)

    print("🔑 Logging in now, please wait...")
    driver.find_element(By.ID, "myuser").clear()
    driver.find_element(By.ID, "myuser").send_keys(someone)
    driver.find_element(By.ID, "mypass").clear()
    driver.find_element(By.ID, "mypass").send_keys(logmein)
    driver.find_element(By.ID, "mycode").clear()
    driver.find_element(By.ID, "mycode").send_keys(mecode)
    driver.find_element(By.ID, "myok").click()

    print("⏳ Waiting for login to complete and dashboard to load...")
    time.sleep(15)

    print("⏳ Waiting for dashboard metrics to resolve...")
    attempts = 0
    while attempts < 30:
        raw_val = driver.find_element(By.ID, "pct_balance").get_attribute(
            "value"
        )
        if raw_val and "loading" not in raw_val.lower():
            try:
                ui_balance = float(raw_val)
                break
            except ValueError:
                pass
        time.sleep(1)
        attempts += 1
    else:
        ui_balance = float(
            driver.find_element(By.ID, "pct_balance").get_attribute("value")
        )

    driver.find_element(By.ID, "b_min").click()

    if keep_old_data:
        print(
            "💾 [WATCHDOG RECOVERY] Page refreshed. Keeping variables intact to let loop catch true balance."
        )
        return

    if saved_state and (
        time.time() - saved_state.get("last_seen_timestamp", 0) > 55
    ):
        time_elapsed = time.time() - saved_state["last_seen_timestamp"]
        print(
            f"🚨 [Startup Recovery] Bot was offline for {round(time_elapsed, 1)} seconds! Restoring previous state..."
        )

        origiun = saved_state.get("origiun", ui_balance)
        fox = saved_state["fox"]
        kitty = saved_state["kitty"]
        mookie = saved_state["mookie"]
        bear = saved_state["bear"]
        kool = bear * 10
        sevens = bear * 6.9
        eights = bear * 7.9
        fart = saved_state["fart"]
        scratchPad = saved_state["scratchPad"]
        litterbox = saved_state["litterbox"]

        bocance = driver.find_element(By.ID, "pct_balance").get_attribute(
            "value"
        )
        viagra = float(bocance)
        if (viagra == round((scratchPad + kitty), 8)) or (
            viagra == round((litterbox - kitty), 8)
        ):
            scratchPad = viagra
            litterbox = viagra
        mile = saved_state["mile"]
        lastLeap = saved_state["lastLeap"]
        heartbeat = True

    else:
        print("🚀 Fresh start. Calculating base initial variables.")
        origiun = float(ui_balance)
        fox = origiun
        yobbo = origiun / 144000
        bear = round(yobbo, 8)
        kitty = bear
        fart = 1
        mookie = origiun
        kool = bear * 10
        sevens = bear * 6.9
        eights = bear * 7.9
        scratchPad = float(fox)
        litterbox = float(fox)
        lastLeap = (math.floor(origiun / kool)) * kool
        mile = (math.floor(origiun / kool)) * kool
        heartbeat = True


# ---------------------------
# BOT LOGIC
# ---------------------------
def runCatBot(driver, someone, logmein, mecode):
    global fox, kitty, heartbeat, lastLeap, mookie, scratchPad, litterbox, origiun, mile, fart

    becance = driver.find_element(By.ID, "pct_balance").get_attribute("value")
    mookie = float(becance)

    if (mookie == scratchPad) or (mookie == litterbox):
        fox = float(mookie)
        heartbeat = True
        if fox >= (mile + (kool * fart)):
            lastLeap = float((math.floor(fox / kool)) * kool)
            kitty = bear
            fart = 1
            mile = float((math.floor(fox / kool)) * kool)
            print("[System] Upper handbrake triggered")

        if (
            (fox > (((math.floor(fox / kool)) * kool) + sevens))
            and (fox < (((math.floor(fox / kool)) * kool) + eights))
            and (fox > lastLeap)
        ):
            lastLeap = float(fox)
            kitty = kitty * 2

        if (
            (fox > (((math.floor(fox / kool)) * kool) + sevens))
            and (fox < (((math.floor(fox / kool)) * kool) + eights))
            and (fox < lastLeap)
        ):
            lastLeap = float(fox)
            fart = 0
            kitty = kitty * 2

        if ((fox >= (lastLeap + (kitty * 10))) and (kitty == bear)) or (
            (fox <= (lastLeap - (kitty * 4))) and (kitty == bear)
        ):
            print("over clicking Stopping bot.")
            if os.path.exists(STATE_FILE):
                os.remove(STATE_FILE)
            heartbeat = False
            driver.quit()
            sys.exit()
        if ((fox >= (lastLeap + (kitty * 6))) and (kitty > bear)) or (
            (fox <= (lastLeap - (kitty * 6))) and (kitty > bear)
        ):
            print("over clicking Stopping bot.")
            if os.path.exists(STATE_FILE):
                os.remove(STATE_FILE)
            heartbeat = False
            driver.quit()
            sys.exit()

        if fox >= (origiun * 1.24):
            print(
                "🔄 Refreshing page, target for compound achived but preserving reseting progress variables..."
            )
            if os.path.exists(STATE_FILE):
                os.remove(STATE_FILE)
            heartbeat = False
            try:
                driver.refresh()
                initialize_bot_process(
                    driver, someone, logmein, mecode, keep_old_data=False
                )
                print("✅ Reset complete. Resuming loop...")
            except Exception as e:
                print(
                    f"⚠️ Error during initialization: {e}. Retrying next cycle..."
                )
                time.sleep(5)

        if fox >= 144000:
            print("🔄 winner winner chicken dinner...")
            heartbeat = False
            driver.quit()
            sys.exit()

        if heartbeat:
            netTreats = f8(fox - origiun)
            print(
                f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Balance: {fox:.8f} | Profit: {netTreats:.8f} | Next Bet: {kitty:.8f}"
            )

            scratchPad = round((fox + kitty), 8)
            litterbox = round((fox - kitty), 8)

            driver.find_element(By.ID, "pct_chance").clear()
            driver.find_element(By.ID, "pct_chance").send_keys(49.5)

            driver.find_element(By.ID, "pct_bet").clear()
            driver.find_element(By.ID, "pct_bet").send_keys(f"{kitty:.8f}")

            driver.find_element(By.ID, "a_lo").click()

            current_state = {
                "origiun": origiun,
                "fox": fox,
                "kitty": kitty,
                "fart": fart,
                "mile": mile,
                "mookie": mookie,
                "bear": bear,
                "scratchPad": scratchPad,
                "litterbox": litterbox,
                "lastLeap": lastLeap,
            }
            save_state(current_state)


# ---------------------------
# BACKGROUND WORKER PROCESS
# ---------------------------
def daemon_worker(someone, logmein, mecode):
    """The master background process execution block."""
    global fox

    # Decouple from terminal standard input and stream outputs directly into the log file
    sys.stdin = open(os.devnull, "r")
    sys.stdout = open(LOG_FILE, "a", buffering=1)
    sys.stderr = open(LOG_FILE, "a", buffering=1)

    print(
        f"\n🚀 --- CatBot Daemon Started (PID: {os.getpid()}) at {time.ctime()} ---"
    )

    # Initialize Headless Firefox safely inside the background process context
    options = Options()
    options.add_argument("--headless")
    GECKODRIVER_PATH = "/usr/bin/geckodriver"
    service = Service(GECKODRIVER_PATH)
    driver = webdriver.Firefox(service=service, options=options)

    try:
        # Initialize the web state and log in
        initialize_bot_process(
            driver, someone, logmein, mecode, keep_old_data=False
        )

        LAST_FOX_VALUE = fox
        LAST_FOX_CHANGE_TIMESTAMP = time.time()

        print("Bot started successfully. Running main loop...")

        while True:
            runCatBot(driver, someone, logmein, mecode)

            if fox != LAST_FOX_VALUE:
                LAST_FOX_VALUE = fox
                LAST_FOX_CHANGE_TIMESTAMP = time.time()

            time_since_fox_changed = time.time() - LAST_FOX_CHANGE_TIMESTAMP
            if time_since_fox_changed > 55:
                print(
                    f"\n🚨 [WATCHDOG] 'fox' hasn't changed in {round(time_since_fox_changed, 1)} seconds! Page likely hung."
                )
                print("🔄 Refreshing page, but preserving variables...")

                try:
                    driver.refresh()
                    initialize_bot_process(
                        driver, someone, logmein, mecode, keep_old_data=True
                    )
                    LAST_FOX_VALUE = fox
                    LAST_FOX_CHANGE_TIMESTAMP = time.time()
                    print(
                        "✅ Reset complete. Resuming loop exactly where progression left off..."
                    )
                except Exception as e:
                    print(
                        f"⚠️ Error during recovery initialization: {e}. Retrying next cycle..."
                    )
                    time.sleep(5)

            time.sleep(0.01)

    except Exception as e:
        print(f"💥 Fatal Engine Crash in Daemon: {e}")
    finally:
        print(f"🛑 Daemon shutting down at {time.ctime()}...")
        driver.quit()


# ---------------------------
# TRUE POSIX DAEMON LAUNCH FORK
# ---------------------------
if __name__ == "__main__":
    print("🔐 --- Just-Dice Bot Security Portal ---")

    # Interactive Phase: Collect terminal inputs safely before separating processes
    someone = input("Enter your username: ")
    try:
        import pwinput

        logmein = pwinput.pwinput(prompt="Enter your password: ", mask="*")
        mecode = pwinput.pwinput(
            prompt="Enter your 2FA code or press Enter if blank: ", mask="*"
        )
    except ImportError:
        import getpass

        logmein = getpass.getpass("Enter your password: ")
        mecode = getpass.getpass(
            "Enter your 2FA code or press Enter if blank: "
        )

    print("\nDetaching process and launching background daemon...")

    # FIRST FORK: Detach from the parent terminal session
    try:
        pid = os.fork()
        if pid > 0:
            # Exit the first parent process back to the terminal prompt
            sys.exit(0)
    except OSError as e:
        print(f"❌ Fork #1 failed: {e}")
        sys.exit(1)

    # Decouple from the parent environment completely
    os.chdir("/")
    os.setsid()
    os.umask(0)

    # SECOND FORK: Ensure the daemon cannot re-acquire a controlling terminal
    try:
        pid = os.fork()
        if pid > 0:
            # Exit the second parent process, leaving the grandchild alive
            sys.exit(0)
    except OSError as e:
        print(f"❌ Fork #2 failed: {e}")
        sys.exit(1)

    # At this point, we are a completely isolated, un-killable background daemon!
    # Run the worker function directly now
    daemon_worker(someone, logmein, mecode)