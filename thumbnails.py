"""Generate compact task and repository thumbnails without dependencies."""
from hashlib import blake2b

SHAPES = {
    "work": '<rect x="121" y="42" width="78" height="96" rx="8"/><path d="M140 69h40m-40 20h40m-40 20h26"/>',
    "admin": '<rect x="106" y="57" width="108" height="70" rx="9"/><path d="m109 63 51 35 51-35"/>',
    "event": '<rect x="111" y="50" width="98" height="82" rx="9"/><path d="M112 73h96m-73-34v22m50-22v22m-44 35h9m21 0h9m-39 16h9"/>',
    "check": '<circle cx="151" cy="82" r="35"/><path d="m176 108 28 28"/>',
    "project": '<path d="M103 61h49l12 15h53v48a8 8 0 0 1-8 8H111a8 8 0 0 1-8-8z"/>',
    "repo": '<circle cx="132" cy="51" r="10"/><circle cx="132" cy="126" r="10"/><circle cx="189" cy="65" r="10"/><path d="M132 62v53m57-39c-2 26-28 33-57 33"/>',
}
COLORS = (("193051", "79c8fc"), ("35234f", "dbadff"), ("173b39", "87dfc6"),
          ("4a2632", "ffb1c9"), ("483316", "ffd48c"))

def render(kind, key):
    digest = blake2b(key.encode(), digest_size=1).digest()[0]
    background, ink = COLORS[digest % len(COLORS)]
    shape = SHAPES.get(kind, SHAPES["project"])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="320" height="180" viewBox="0 0 320 180">
<rect width="320" height="180" fill="#{background}"/>
<path d="M0 151 176 0h144L109 180H0z" fill="#fff" opacity=".045"/>
<g fill="none" stroke="#{ink}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">{shape}</g>
</svg>""".encode()
