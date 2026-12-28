"""Generate Tokyo Night / macOS Developer Terminal Hero & Live Wave SVGs (dark & light)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

FONT_SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
FONT_MONO = "ui-monospace, 'SFMono-Regular', Menlo, Monaco, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": {
        "bg": "#1A1B26",
        "bg_bar": "#16161E",
        "bg_panel": "#14151F",
        "bg_status": "#13141C",
        "border": "#292E42",
        "border_soft": "#23273A",
        "text": "#C0CAF5",
        "text_bright": "#FFFFFF",
        "muted": "#565F89",
        "blue": "#7AA2F7",
        "purple": "#BB9AF7",
        "cyan": "#7DCFFF",
        "green": "#9ECE6A",
        "amber": "#E0AF68",
        "red": "#F7768E",
    },
    "light": {
        "bg": "#F4F5FA",
        "bg_bar": "#E9ECF5",
        "bg_panel": "#ECEEF7",
        "bg_status": "#E2E6F2",
        "border": "#CFD5E6",
        "border_soft": "#DCE0EE",
        "text": "#2E3440",
        "text_bright": "#11131C",
        "muted": "#6C7393",
        "blue": "#2E6BE6",
        "purple": "#7C4DFF",
        "cyan": "#008299",
        "green": "#3E7B27",
        "amber": "#B4690E",
        "red": "#D13B55",
    },
}


def build_terminal_hero(theme_name: str, t: dict) -> str:
    w, h = 1000, 315
    gid = f"termGrad_{theme_name}"
    shim_id = f"termShim_{theme_name}"
    rad_id = f"termGlow_{theme_name}"
    normal_fg = "#13141C" if theme_name == "dark" else "#FFFFFF"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none" shape-rendering="geometricPrecision">
  <defs>
    <style>
      .sans {{ font-family: {FONT_SANS}; }}
      .mono {{ font-family: {FONT_MONO}; }}
    </style>
    <linearGradient id="{gid}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['blue']}"/>
      <stop offset="50%" stop-color="{t['purple']}"/>
      <stop offset="100%" stop-color="{t['cyan']}"/>
    </linearGradient>
    <linearGradient id="{shim_id}" x1="-1" y1="0" x2="0" y2="0">
      <stop offset="0%" stop-color="{t['blue']}" stop-opacity="0.3"/>
      <stop offset="50%" stop-color="{t['cyan']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['purple']}" stop-opacity="0.3"/>
      <animate attributeName="x1" values="-1;1" dur="3.6s" repeatCount="indefinite"/>
      <animate attributeName="x2" values="0;2" dur="3.6s" repeatCount="indefinite"/>
    </linearGradient>
    <radialGradient id="{rad_id}" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{t['purple']}" stop-opacity="0.28"/>
      <stop offset="55%" stop-color="{t['blue']}" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="{t['blue']}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="winClip_{theme_name}">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14"/>
    </clipPath>
    <clipPath id="stageClip_{theme_name}">
      <rect x="692" y="54" width="280" height="214" rx="10"/>
    </clipPath>
    <!-- Live Typewriter Clip Paths (locked 1:1 with cursor x = 32 + width) -->
    <clipPath id="typeClip1_{theme_name}">
      <rect x="32" y="128" width="405" height="28">
        <animate attributeName="width" values="0;405;405;0;0" keyTimes="0;0.24;0.46;0.50;1" dur="10s" begin="-3.0s" repeatCount="indefinite"/>
      </rect>
    </clipPath>
    <clipPath id="typeClip2_{theme_name}">
      <rect x="32" y="128" width="0" height="28">
        <animate attributeName="width" values="0;0;395;395;0" keyTimes="0;0.50;0.74;0.96;1" dur="10s" begin="-3.0s" repeatCount="indefinite"/>
      </rect>
    </clipPath>
  </defs>

  <g clip-path="url(#winClip_{theme_name})">
    <!-- Terminal body -->
    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{t['bg']}"/>

    <!-- Title bar -->
    <rect x="1" y="1" width="{w - 2}" height="38" fill="{t['bg_bar']}"/>
    <line x1="1" y1="39" x2="{w - 1}" y2="39" stroke="{t['border']}" stroke-width="1"/>
    <!-- Animated top neon border sweep -->
    <rect x="1" y="1" width="{w - 2}" height="3" fill="url(#{shim_id})"/>

    <!-- macOS Traffic Lights -->
    <circle cx="24" cy="21" r="6" fill="#FF5F56"/>
    <circle cx="44" cy="21" r="6" fill="#FFBD2E"/>
    <circle cx="64" cy="21" r="6" fill="#27C93F"/>

    <!-- Window title -->
    <text x="480" y="25" text-anchor="middle" class="mono" font-size="12" font-weight="600" fill="{t['muted']}">
      parthiv@kaviq-studio: ~/parthiv14p — zsh
    </text>

    <!-- Pulsing Live Status Beacon -->
    <circle cx="892" cy="21" r="4" fill="{t['green']}"/>
    <circle cx="892" cy="21" r="4" fill="none" stroke="{t['green']}" stroke-width="1.4">
      <animate attributeName="r" values="4;10;4" dur="2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.9;0;0.9" dur="2s" repeatCount="indefinite"/>
    </circle>
    <text x="905" y="25" class="mono" font-size="11" font-weight="700" fill="{t['green']}">ONLINE</text>

    <!-- Left Console Column -->
    <text x="32" y="74" class="mono" font-size="13.5" font-weight="700" fill="{t['purple']}">❯</text>
    <text x="48" y="74" class="mono" font-size="13.5" font-weight="600" fill="{t['cyan']}">whoami</text>
    <text x="108" y="74" class="mono" font-size="13" fill="{t['muted']}">--creative-dev --live</text>

    <text x="32" y="118" class="sans" font-size="40" font-weight="800" letter-spacing="-1.1" fill="{t['text_bright']}">Parthiv Patel</text>
    <text x="304" y="116" class="mono" font-size="16" font-weight="700" fill="{t['blue']}">@parthiv14p</text>

    <!-- Animated Alternating Typewriter Lines -->
    <g clip-path="url(#typeClip1_{theme_name})">
      <text x="32" y="148" class="mono" font-size="14" font-weight="600" fill="{t['cyan']}">
        Creative Developer · 3D Web &amp; Motion Architect
      </text>
    </g>
    <g clip-path="url(#typeClip2_{theme_name})">
      <text x="32" y="148" class="mono" font-size="14" font-weight="600" fill="{t['purple']}">
        Full-Stack Systems · TypeScript · Python · AI
      </text>
    </g>
    <!-- Gliding Block Cursor locked 1:1 to clipPath right edge (32 + width) -->
    <rect x="439" y="133" width="9" height="19" rx="1.5" fill="{t['blue']}">
      <animate attributeName="x" values="34;439;439;34;34;429;429;34" keyTimes="0;0.24;0.46;0.50;0.50;0.74;0.96;1" dur="10s" begin="-3.0s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="1;0.28;1" dur="0.9s" repeatCount="indefinite"/>
    </rect>

    <text x="32" y="188" class="mono" font-size="13.5" font-weight="700" fill="{t['purple']}">❯</text>
    <text x="48" y="188" class="mono" font-size="13.5" font-weight="600" fill="{t['cyan']}">cat</text>
    <text x="80" y="188" class="mono" font-size="13.5" fill="{t['text']}">studio.config.ts</text>

    <text x="32" y="216" class="mono" font-size="12.5" fill="{t['muted']}">1</text>
    <text x="52" y="216" class="mono" font-size="12.5">
      <tspan fill="{t['purple']}">const</tspan>
      <tspan fill="{t['blue']}"> studio</tspan>
      <tspan fill="{t['muted']}"> = </tspan>
      <tspan fill="{t['green']}">"KAVIQ — Brand, 3D Web &amp; Software"</tspan>
      <tspan fill="{t['muted']}">;</tspan>
    </text>

    <text x="32" y="239" class="mono" font-size="12.5" fill="{t['muted']}">2</text>
    <text x="52" y="239" class="mono" font-size="12.5">
      <tspan fill="{t['purple']}">const</tspan>
      <tspan fill="{t['blue']}"> craft</tspan>
      <tspan fill="{t['muted']}">  = [</tspan>
      <tspan fill="{t['amber']}">"Three.js / GSAP"</tspan>
      <tspan fill="{t['muted']}">, </tspan>
      <tspan fill="{t['amber']}">"Next.js"</tspan>
      <tspan fill="{t['muted']}">, </tspan>
      <tspan fill="{t['amber']}">"Python"</tspan>
      <tspan fill="{t['muted']}">, </tspan>
      <tspan fill="{t['amber']}">"Flutter"</tspan>
      <tspan fill="{t['muted']}">];</tspan>
    </text>

    <text x="32" y="262" class="mono" font-size="12.5" fill="{t['muted']}">3</text>
    <text x="52" y="262" class="mono" font-size="12.5">
      <tspan fill="{t['purple']}">const</tspan>
      <tspan fill="{t['blue']}"> base</tspan>
      <tspan fill="{t['muted']}">   = </tspan>
      <tspan fill="{t['green']}">"Patan, Gujarat, India"</tspan>
      <tspan fill="{t['muted']}">  // </tspan>
      <tspan fill="{t['cyan']}">parthivptl.vercel.app</tspan>
    </text>

    <!-- Right Interactive 3D & Studio Telemetry Pane -->
    <rect x="692" y="54" width="280" height="214" rx="10" fill="{t['bg_panel']}" stroke="{t['border_soft']}" stroke-width="1.2"/>
    <g clip-path="url(#stageClip_{theme_name})">
      <circle cx="832" cy="154" r="95" fill="url(#{rad_id})">
        <animate attributeName="r" values="82;104;82" dur="4s" repeatCount="indefinite"/>
      </circle>
      <!-- Moving horizontal HUD scanline -->
      <line x1="692" y1="92" x2="972" y2="92" stroke="{t['cyan']}" stroke-width="1.2" opacity="0.24">
        <animate attributeName="y1" values="90;224;90" dur="4.4s" repeatCount="indefinite"/>
        <animate attributeName="y2" values="90;224;90" dur="4.4s" repeatCount="indefinite"/>
      </line>
    </g>

    <text x="710" y="77" class="mono" font-size="10.5" font-weight="700" letter-spacing="1.1" fill="{t['muted']}">STAGE // KAVIQ-3D</text>
    <text x="954" y="77" text-anchor="end" class="mono" font-size="10.5" font-weight="700" fill="{t['cyan']}">60 FPS</text>
    <line x1="708" y1="88" x2="956" y2="88" stroke="{t['border_soft']}" stroke-width="1"/>

    <!-- Animated 3D Orbital Gyroscope + Floating Isometric Cube + Sonar -->
    <g transform="translate(832, 154)">
      <!-- Sonar radar pulse -->
      <circle cx="0" cy="0" r="18" fill="none" stroke="{t['cyan']}" stroke-width="1.2">
        <animate attributeName="r" values="16;64" dur="3.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.65;0" dur="3.2s" repeatCount="indefinite"/>
      </circle>

      <!-- Orbital Ring 1 (tilted +32deg) -->
      <g transform="rotate(32)">
        <ellipse cx="0" cy="0" rx="56" ry="20" stroke="{t['blue']}" stroke-width="1.1" stroke-dasharray="5 4" opacity="0.65"/>
        <circle r="3.8" fill="{t['cyan']}">
          <animateMotion path="M 56 0 A 56 20 0 1 0 -56 0 A 56 20 0 1 0 56 0" dur="6s" repeatCount="indefinite"/>
        </circle>
      </g>

      <!-- Orbital Ring 2 (tilted -32deg) -->
      <g transform="rotate(-32)">
        <ellipse cx="0" cy="0" rx="56" ry="20" stroke="{t['purple']}" stroke-width="1.1" opacity="0.55"/>
        <circle r="3.8" fill="{t['purple']}">
          <animateMotion path="M -56 0 A 56 20 0 1 1 56 0 A 56 20 0 1 1 -56 0" dur="8s" repeatCount="indefinite"/>
        </circle>
      </g>

      <!-- Floating Isometric 3D Cube -->
      <g stroke="url(#{gid})" stroke-width="1.9" stroke-linejoin="round">
        <animateTransform attributeName="transform" type="translate" values="0,-4;0,4;0,-4" dur="3.4s" repeatCount="indefinite"/>
        <polygon points="0,-26 24,-12 24,14 0,28 -24,14 -24,-12" fill="none"/>
        <polyline points="-24,-12 0,2 24,-12" fill="none"/>
        <line x1="0" y1="2" x2="0" y2="28"/>
      </g>
    </g>

    <!-- Equalizer / shader pulse bars at bottom of right pane -->
    <g transform="translate(710, 228)">
      <text x="0" y="14" class="mono" font-size="10.5" font-weight="600" fill="{t['muted']}">WebGL · GSAP · AI</text>
      <rect x="184" y="8" width="4" height="10" rx="2" fill="{t['blue']}">
        <animate attributeName="height" values="5;15;5" dur="1.1s" repeatCount="indefinite"/>
        <animate attributeName="y" values="11;1;11" dur="1.1s" repeatCount="indefinite"/>
      </rect>
      <rect x="193" y="4" width="4" height="14" rx="2" fill="{t['purple']}">
        <animate attributeName="height" values="15;4;15" dur="0.9s" repeatCount="indefinite"/>
        <animate attributeName="y" values="1;12;1" dur="0.9s" repeatCount="indefinite"/>
      </rect>
      <rect x="202" y="6" width="4" height="12" rx="2" fill="{t['cyan']}">
        <animate attributeName="height" values="7;16;7" dur="1.3s" repeatCount="indefinite"/>
        <animate attributeName="y" values="9;0;9" dur="1.3s" repeatCount="indefinite"/>
      </rect>
      <rect x="211" y="9" width="4" height="9" rx="2" fill="{t['green']}">
        <animate attributeName="height" values="14;5;14" dur="1.0s" repeatCount="indefinite"/>
        <animate attributeName="y" values="2;11;2" dur="1.0s" repeatCount="indefinite"/>
      </rect>
      <rect x="220" y="6" width="4" height="12" rx="2" fill="{t['amber']}">
        <animate attributeName="height" values="6;15;6" dur="1.2s" repeatCount="indefinite"/>
        <animate attributeName="y" values="10;1;10" dur="1.2s" repeatCount="indefinite"/>
      </rect>
      <rect x="229" y="8" width="4" height="10" rx="2" fill="{t['red']}">
        <animate attributeName="height" values="13;5;13" dur="0.95s" repeatCount="indefinite"/>
        <animate attributeName="y" values="3;11;3" dur="0.95s" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Bottom tmux / nvim status bar -->
    <rect x="1" y="285" width="{w - 2}" height="29" fill="{t['bg_status']}"/>
    <line x1="1" y1="285" x2="{w - 1}" y2="285" stroke="{t['border']}" stroke-width="1"/>
    <rect x="1" y="285" width="76" height="29" fill="{t['blue']}"/>
    <text x="39" y="304" text-anchor="middle" class="mono" font-size="11.5" font-weight="800" fill="{normal_fg}">NORMAL</text>
    <text x="92" y="304" class="mono" font-size="11.5" font-weight="600" fill="{t['purple']}">⎇ main*</text>
    <text x="172" y="304" class="mono" font-size="11.5" fill="{t['muted']}">studio.config.ts [utf-8]</text>
    <text x="974" y="304" text-anchor="end" class="mono" font-size="11.5" font-weight="600" fill="{t['cyan']}">Open for collaborations</text>
  </g>

  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="none" stroke="{t['border']}" stroke-width="1.3"/>
</svg>
"""


def build_live_wave(theme_name: str, t: dict) -> str:
    """Flowing dual-sine Tokyo Night wave divider with live telemetry pill."""
    w, h = 1000, 66
    grad1 = f"waveG1_{theme_name}"
    grad2 = f"waveG2_{theme_name}"

    # Tileable 500px-wavelength paths repeated across 2000px so translateX(-500) loops seamlessly
    pts1 = []
    pts2 = []
    for x in range(0, 2001, 25):
        import math
        y1 = 33 + 11 * math.sin((x / 500.0) * 2 * math.pi)
        y2 = 33 + 9 * math.cos((x / 500.0) * 2 * math.pi + 0.8)
        pts1.append(f"{x},{y1:.1f}")
        pts2.append(f"{x},{y2:.1f}")

    p1 = "M " + " L ".join(pts1)
    p2 = "M " + " L ".join(pts2)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" fill="none" shape-rendering="geometricPrecision">
  <defs>
    <style>
      .mono {{ font-family: {FONT_MONO}; }}
    </style>
    <linearGradient id="{grad1}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['blue']}" stop-opacity="0.15"/>
      <stop offset="50%" stop-color="{t['cyan']}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{t['purple']}" stop-opacity="0.15"/>
    </linearGradient>
    <linearGradient id="{grad2}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['purple']}" stop-opacity="0.1"/>
      <stop offset="50%" stop-color="{t['purple']}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{t['blue']}" stop-opacity="0.1"/>
    </linearGradient>
    <clipPath id="waveClip_{theme_name}">
      <rect x="0" y="0" width="{w}" height="{h}"/>
    </clipPath>
  </defs>

  <g clip-path="url(#waveClip_{theme_name})">
    <path d="{p2}" stroke="url(#{grad2})" stroke-width="1.8" fill="none">
      <animateTransform attributeName="transform" type="translate" from="0,0" to="-500,0" dur="7s" repeatCount="indefinite"/>
    </path>
    <path d="{p1}" stroke="url(#{grad1})" stroke-width="2.2" fill="none">
      <animateTransform attributeName="transform" type="translate" from="-500,0" to="0,0" dur="5.2s" repeatCount="indefinite"/>
    </path>
  </g>

  <rect x="330" y="18" width="340" height="30" rx="15" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.2"/>
  <circle cx="352" cy="33" r="4" fill="{t['cyan']}">
    <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite"/>
  </circle>
  <text x="508" y="37" text-anchor="middle" class="mono" font-size="11" font-weight="700" letter-spacing="1" fill="{t['text']}">
    LIVE ANALYTICS &amp; CONTRIBUTION PULSE
  </text>
</svg>
"""


def main() -> None:
    for name, t in THEMES.items():
        (ASSETS / f"terminal-hero-{name}.svg").write_text(
            build_terminal_hero(name, t), encoding="utf-8"
        )
        (ASSETS / f"live-wave-{name}.svg").write_text(
            build_live_wave(name, t), encoding="utf-8"
        )
    print(f"Generated animated terminal hero & live wave SVGs in {ASSETS}")


if __name__ == "__main__":
    main()
