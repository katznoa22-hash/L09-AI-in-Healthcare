"""Step 8A resource and usage precheck: RAM, recommended workers, auth method (no secrets shown), rough token estimate. No model calls."""
import json, os, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import loop_core as lc
free = lc.avail_gb()
print(f"Free RAM (available): {free:.2f} GB")
print(f"Safe parallel workers now: {lc.safe_workers(4)}   (4 only if >= {0.8 + 4 * 0.35:.1f} GB free)")
r = subprocess.run(["claude", "auth", "status"], capture_output=True, text=True, encoding="utf-8")
try:
    a = json.loads(r.stdout)
    print(f"Claude auth: loggedIn={a.get('loggedIn')} method={a.get('authMethod')} provider={a.get('apiProvider')}")
except ValueError:
    print("Claude auth: could not be determined")
print("ANTHROPIC_API_KEY set:", "ANTHROPIC_API_KEY" in os.environ, "| ANTHROPIC_AUTH_TOKEN set:", "ANTHROPIC_AUTH_TOKEN" in os.environ)
print("-> claude.ai login, no API key: `claude -p` should use the subscription,")
print("   not separate API billing.")
print("   Not verifiable locally: whether subscription limits or 'extra usage' apply.")
print("   cost_usd in the results is a CLI estimate, not billing.")
print("\nRough estimate per version (80 calls, no calls made; real values will be logged):")
print("  60 translation calls: ~1.5k input (mostly cached) + 0.2-0.6k output each")
print("  20 judge calls:       ~2.5k input + ~0.25k output each")
print("  => ~140k input tokens (cached-heavy) and ~40k output tokens per version; uncertain (x2)")
