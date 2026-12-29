"""VideoFetch · console mode. It also installs and updates the parts in SISTEMA (--update).

The logic is in the videofetch folder; this file only asks, starts it and tells the result.

Project:   VideoFetch v2.1.4
Authors:   Juan Bautista Galisteo Marqués (@juangalisteo)
           Juan Manuel Casado Triguero (@juanmacasado)
License:   GPL-3.0-or-later (see LICENSE)
Copyright (C) 2026 Juan Bautista Galisteo Marqués and Juan Manuel Casado Triguero.
This program is free software: you can redistribute it and/or modify it under the terms
of the GNU General Public License, version 3 or (at your option) any later version.
"""
import argparse
import sys

from idiomas import LANGUAGES, get_language, set_language, translate
from videofetch.config import BROWSERS, DOWNLOADS, QUALITIES, WHISPER_MODEL, WHISPER_MODELS
from videofetch.downloader import download
from videofetch.ffmpeg import find_tool
from videofetch.files import prepare_destination
from videofetch.history import add_history
from videofetch.links import normalize_link
from videofetch.request import DownloadRequest
from videofetch.updates import describe_tools, update


def print_section(title):
    print("\n" + "=" * 68)
    print("  " + title)
    print("=" * 68)


def collect_urls():
    print_section(translate("c_step2"))
    print(translate("c_paste"))
    print(translate("c_more"))
    print(translate("c_finish"))
    print(translate("c_exit"))
    urls = []
    while True:
        label = translate("c_link", count=len(urls) + 1)
        if urls:
            label += translate("c_enter_download", count=len(urls))
        url = input(label + ": ").strip()
        if url.lower() in ("salir", "exit"):
            return []
        if not url:
            return urls
        url = normalize_link(url)
        if not url:
            print(translate("c_invalid_link"))
            continue
        if url in urls:
            print(translate("c_duplicate"))
            continue
        urls.append(url)
        print(translate("c_added", count=len(urls)))
        print(translate("c_another"))


def find_language(argv):
    """Reads --lang from the raw arguments so help and messages use it before parsing."""
    for index, arg in enumerate(argv):
        if arg == "--lang" and index + 1 < len(argv):
            return argv[index + 1]
        if arg.startswith("--lang="):
            return arg.split("=", 1)[1]
    return None


def read_arguments():
    parser = argparse.ArgumentParser(description=translate("c_description"))
    parser.add_argument("urls", nargs="*")
    parser.add_argument("--quality", choices=QUALITIES, default="original")
    parser.add_argument("--mp3", action="store_true", help=translate("c_help_mp3"))
    parser.add_argument("--cookies", choices=sorted(BROWSERS), help=translate("c_help_cookies"))
    parser.add_argument("--nombre", "--name", dest="nombre", help=translate("c_help_name"))
    parser.add_argument("--lang", choices=LANGUAGES, help=translate("c_help_lang"))
    parser.add_argument("--srt", action="store_true", help=translate("c_help_srt"))
    parser.add_argument("--srt-lang", choices=LANGUAGES, help=translate("c_help_srt_lang"))
    parser.add_argument("--whisper-model", choices=WHISPER_MODELS, default=WHISPER_MODEL,
                        help=translate("c_help_whisper_model"))
    parser.add_argument("--playlist", action="store_true", help=translate("c_help_playlist"))
    parser.add_argument("--output", "--destino", dest="output", help=translate("c_help_output"))
    parser.add_argument("--update", action="store_true")
    parser.add_argument("--check", action="store_true")
    return parser.parse_args()


def show_tools(args):
    for line in describe_tools():
        print(line)
    print(translate("c_destination"), args.output or DOWNLOADS)
    return 0


def ask_format(output):
    """Menu with the formats. Returns (quality, audio), or None to exit."""
    print_section(translate("c_header"))
    print(translate("c_saved_in", path=output))
    print_section(translate("c_step1"))
    for key in ("c_opt1", "c_opt2", "c_opt3", "c_opt4", "c_opt0"):
        print(translate(key))
    options = {"": ("original", False), "1": ("720", False), "2": ("1080", False), "3": ("original", False),
               "4": ("original", True), "0": None}
    while True:
        choice = input(translate("c_choose")).strip()
        if choice in options:
            return options[choice]
        print(translate("c_bad_option"))


def show_progress(kind, text=""):
    if kind != "progress":
        print("  " + str(text))


def download_all(urls, args, output, quality, audio):
    """Downloads the links one by one. Returns how many failed."""
    print_section(translate("c_running"))
    print(translate("c_in_list"), len(urls))
    if audio:
        print(translate("c_format_mp3"))
    else:
        print(translate("c_quality"), translate("c_best") if quality == "original" else quality + "p")
    print(translate("c_save_in"), output)
    print(translate("c_ctrl_c"))
    failures = 0
    for index, url in enumerate(urls, 1):
        print_section(translate("c_link_of", index=index, count=len(urls)))
        print("  " + url + "\n", flush=True)
        result = download(DownloadRequest(
            url, output, quality, audio, custom_name=args.nombre, browser=args.cookies, playlist=args.playlist,
            subtitles=(args.srt_lang or get_language()) if args.srt else None,
            subtitle_model=args.whisper_model), notify=show_progress)
        if result.ok:
            add_history(result.files, url)
        else:
            failures += 1
    return failures


def show_summary(total, failures, output):
    print_section(translate("c_summary"))
    print(translate("c_ok", count=total - failures))
    print(translate("c_errors", count=failures))
    print(translate("c_folder"), output)
    if failures:
        print(translate("c_repeat"))


def run_downloads(args):
    if not find_tool("ffmpeg"):
        print(translate("c_no_ffmpeg"))
        return 1
    try:
        output = prepare_destination(args.output or DOWNLOADS)
    except OSError:
        print(translate("c_bad_destination", path=args.output))
        return 1
    urls, quality, audio = args.urls, args.quality, args.mp3
    if not urls:
        chosen = ask_format(output)
        if chosen is None:
            return 0
        quality, audio = chosen
        urls = collect_urls()
    if not urls:
        print(translate("c_no_links"))
        return 0
    urls = [normalize_link(url) for url in urls]
    if None in urls:
        print(translate("c_full_links"))
        return 1
    failures = download_all(urls, args, output, quality, audio)
    show_summary(len(urls), failures, output)
    return 1 if failures else 0


def main():
    lang = find_language(sys.argv[1:])
    if lang in LANGUAGES:
        set_language(lang)
    args = read_arguments()
    if args.update:
        return update()
    return show_tools(args) if args.check else run_downloads(args)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (KeyboardInterrupt, EOFError):
        print(translate("c_cancelled"))
