import argparse
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional, Tuple

try:
    import pyperclip
except ImportError:
    print("未找到 pyperclip，请先执行：pip install pyperclip")
    sys.exit(1)

try:
    from pynput.keyboard import Controller, Key
except ImportError:
    # 仅在自动模式下需要，格式化模式仍可运行
    Controller = None  # type: ignore
    Key = None  # type: ignore


PATTERN = re.compile(
    r"歌曲名[：:]\s*(?P<title>.+?)\s*[，,]\s*歌手名[：:]\s*(?P<artist>.+?)"
    r"(?:\s*[，,]\s*专辑名[：:]\s*(?P<album>.+))?$"
)

DEFAULT_SHORTCUT = r"D:\编程\常用的python脚本\识曲名转换\听歌识曲.lnk"
DEFAULT_TIMEOUT = 30.0
DEFAULT_PRESS_INTERVAL = 0.8
DEFAULT_POLL_INTERVAL = 0.3
BACKTICK_KEY = "`"


def format_clip_text(raw: str) -> str | None:
    """Match the clipboard text and return `title - artist` if it fits."""
    match = PATTERN.fullmatch(raw.strip())
    if not match:
        return None
    title = match.group("title").strip()
    artist = match.group("artist").strip()
    if not title or not artist:
        return None
    return f"{title} - {artist}"


def run_clipboard_formatter() -> None:
    """Simple clipboard formatter: input raw info, output 当前歌曲:Title - Artist."""
    print("开始监听剪贴板，按 Ctrl+C 退出。")
    last_seen = None

    while True:
        try:
            current = pyperclip.paste()
        except pyperclip.PyperclipException as exc:
            print(f"读取剪贴板失败：{exc}")
            time.sleep(1)
            continue

        if current != last_seen:
            formatted = format_clip_text(current)
            if formatted:
                output = f"当前歌曲:{formatted}"
                if output == current:
                    last_seen = current
                    time.sleep(0.5)
                    continue
                try:
                    pyperclip.copy(output)
                    last_seen = output
                    print(f"已转换：{output}")
                except pyperclip.PyperclipException as exc:
                    print(f"写入剪贴板失败：{exc}")
            else:
                last_seen = current

        time.sleep(DEFAULT_POLL_INTERVAL)


def trigger_shortcut(shortcut_path: str) -> None:
    """Launch the .lnk to drive external macro."""
    shortcut = Path(shortcut_path)
    if not shortcut.exists():
        print(f"快捷方式不存在: {shortcut}")
        return
    try:
        subprocess.Popen(["cmd", "/c", "start", "", str(shortcut)], shell=False)
        print(f"已触发快捷方式: {shortcut}")
    except OSError as exc:
        print(f"启动快捷方式失败: {exc}")


def press_key(keyboard: Controller, key: str | Key) -> None:
    keyboard.press(key)
    keyboard.release(key)


def run_macro_automation(
    shortcut_path: str = DEFAULT_SHORTCUT,
    timeout: float = DEFAULT_TIMEOUT,
    press_interval: float = DEFAULT_PRESS_INTERVAL,
    poll_interval: float = DEFAULT_POLL_INTERVAL,
) -> None:
    """Drive the macro: trigger shortcut, spam ` key until new song, confirm twice -> ESC."""
    if Controller is None or Key is None:
        print("未找到 pynput，请先执行：pip install pynput")
        sys.exit(1)

    keyboard = Controller()
    last_clip: Optional[str] = None
    last_song: Optional[str] = None
    last_esc_song: Optional[str] = None
    repeat_count = 0
    last_activity = time.monotonic()
    last_press = 0.0

    trigger_shortcut(shortcut_path)

    while True:
        now = time.monotonic()

        # 如果超过超时时间没有获取到新的歌曲，重触发快捷方式
        if now - last_activity >= timeout:
            trigger_shortcut(shortcut_path)
            last_activity = now

        # 间隔按下反引号，驱动外部宏刷新歌曲
        if now - last_press >= press_interval:
            press_key(keyboard, BACKTICK_KEY)
            last_press = now

        try:
            current = pyperclip.paste()
        except pyperclip.PyperclipException as exc:
            print(f"读取剪贴板失败：{exc}")
            time.sleep(poll_interval)
            continue

        if current != last_clip:
            last_clip = current
            formatted = format_clip_text(current)
            if not formatted:
                time.sleep(poll_interval)
                continue

            output = f"当前歌曲:{formatted}"
            try:
                pyperclip.copy(output)
            except pyperclip.PyperclipException as exc:
                print(f"写入剪贴板失败：{exc}")
                time.sleep(poll_interval)
                continue

            last_clip = output
            last_activity = now
            trigger_shortcut(shortcut_path)
            print(f"捕获到歌曲：{output}")

            if formatted == last_song:
                repeat_count += 1
            else:
                last_song = formatted
                repeat_count = 1

            if repeat_count >= 2:
                if formatted == last_esc_song:
                    repeat_count = 2  # 已经触发过该歌曲的 ESC，保持计数不上升
                    time.sleep(poll_interval)
                    continue

                press_key(keyboard, Key.esc)
                print("同一歌曲出现两次，已按下 ESC。")
                last_esc_song = formatted
                last_song = None
                repeat_count = 0

        time.sleep(poll_interval)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="剪贴板歌曲名转换 & 宏自动化")
    parser.add_argument(
        "--mode",
        choices=["format", "auto"],
        default="format",
        help="format: 仅转换剪贴板；auto: 触发宏并自动监听",
    )
    parser.add_argument(
        "--shortcut",
        default=DEFAULT_SHORTCUT,
        help="听歌识曲快捷方式路径 (.lnk)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=DEFAULT_TIMEOUT,
        help="未获取到新歌曲时重新触发快捷方式的秒数",
    )
    parser.add_argument(
        "--press-interval",
        type=float,
        default=DEFAULT_PRESS_INTERVAL,
        help="按下反引号触发宏的间隔秒数",
    )
    parser.add_argument(
        "--poll-interval",
        type=float,
        default=DEFAULT_POLL_INTERVAL,
        help="轮询剪贴板的间隔秒数",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    try:
        if args.mode == "auto":
            run_macro_automation(
                shortcut_path=args.shortcut,
                timeout=args.timeout,
                press_interval=args.press_interval,
                poll_interval=args.poll_interval,
            )
        else:
            run_clipboard_formatter()
    except KeyboardInterrupt:
        print("\n已退出。")
