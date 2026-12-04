"""Private local key storage, excluded from Git."""
# 保存和读取本机指导服务的 Key。
import argparse
import getpass
import os
import sys
import warnings
from pathlib import Path
import tempfile

from openrouter_engine import OpenRouterError, validate_api_key

KEY_FILE = Path(__file__).resolve().parents[1] / ".openrouter-key"


# 读取并检查保存的 Key。
def load_api_key():
    try:
        value = KEY_FILE.read_text(encoding="ascii").strip()
    except FileNotFoundError:
        return ""
    except (OSError, UnicodeError) as exc:
        raise OpenRouterError("Cannot read the saved OpenRouter key. Use --set-api-key to replace it.",
                              retryable=False) from exc
    return validate_api_key(value) if value else ""


# 安全保存 Key，写完再替换旧文件。
def save_api_key(value):
    key = validate_api_key(value)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="ascii", dir=KEY_FILE.parent,
                                         prefix=".openrouter-key.", delete=False) as output:
            temporary = Path(output.name)
            os.fchmod(output.fileno(), 0o600)
            output.write(key + "\n")
        os.replace(temporary, KEY_FILE)
    except OSError as exc:
        raise OpenRouterError("Cannot save the OpenRouter key locally. Check project directory permissions.",
                              retryable=False) from exc
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


# 读取参数，启动程序。
def main(argv=None):
    parser = argparse.ArgumentParser(description="Set the private API key used by touchscreen AI coaching")
    parser.add_argument("--set-api-key", action="store_true", help="Save or replace the local OpenRouter key")
    args = parser.parse_args(argv)
    if not args.set_api_key:
        parser.print_help()
        return 2
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            key = getpass.getpass("OpenRouter API Key (hidden): ")
        save_api_key(key)
    except (EOFError, KeyboardInterrupt):
        print("API key setup cancelled.", file=sys.stderr)
        return 1
    except getpass.GetPassWarning:
        print("Cannot hide key input. Use a Pi Terminal or an SSH session with a terminal.", file=sys.stderr)
        return 1
    except OpenRouterError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print("OpenRouter key saved locally for touchscreen coaching.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
