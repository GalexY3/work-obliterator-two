"""Draw the ten original monster silhouettes as inline SVG."""
import json

PALETTE = ("#a9d8bd", "#a9dfd9", "#8cccee", "#abbaff", "#b6a2ee",
           "#ed9ec4", "#f79a99", "#76cfe8", "#ef92ff", "#ffcb81")
BODIES = (
    '<path d="M22 55c0-23 20-31 34-18 17-11 38-1 35 20-3 15-64 17-69-2z"/>',
    '<path d="M28 66l8-29 12-15 9 10 10-13 13 14 9 33-16-5-12 8-12-8z"/>',
    '<path d="M28 61c4-15-6-32 10-36l18 11 18-11c16 4 6 21 10 36l-11-7-17 13-17-13z"/>',
    '<path d="M19 48l19-14 3-13 15 13 15-13 3 13 19 14-9 13-18-8-10 15-10-15-18 8z"/>',
    '<path d="M15 54l21-18 18-2 14-14 8 15 20 9-9 18-23-8-14 12-13-14z"/>',
    '<path d="M13 57l20-28 15 12 8-22 8 22 15-12 20 28-21-5-10 14-12-5-12 5-10-14z"/>',
    '<path d="M18 61l7-21 17-9 14-16 14 16 17 9 7 21-19 4-8-13-11 16-11-16-8 13z"/>',
    '<path d="M8 47c15-20 44-27 75-16l19-12-5 25 8 15-25-3c-28 15-57 12-72-9z"/>',
    '<path d="M12 43l20-4-10-17 23 10 11-18 11 18 23-10-10 17 20 4-19 12 12 12-24-5-13 10-13-10-24 5 12-12z"/>',
    '<path d="M56 12l31 15 10 22-18 17H33L15 49l10-22z"/><path d="m9 28 9-7m76 0 9 7M56 3v6" stroke-width="4"/>',
)

def draw(level):
    hue = PALETTE[level - 1]
    eye = '<circle cx="47" cy="47" r="3"/><circle cx="65" cy="47" r="3"/>'
    if level == 8:
        eye = '<circle cx="31" cy="42" r="3"/>'
    if level == 9:
        eye += '<circle cx="56" cy="40" r="3"/>'
    if level == 10:
        eye = '<path d="M38 46q18-17 36 0-18 17-36 0z"/><circle cx="56" cy="46" r="4" fill="#fff2cb"/>'
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 112 76" aria-hidden="true">'
        f'<g fill="{hue}" stroke="{hue}" stroke-linejoin="round">{BODIES[level - 1]}</g>'
        f'<g fill="#191921">{eye}</g></svg>'
    )

if __name__ == "__main__":
    print(json.dumps([draw(level) for level in range(1,11)], separators=(",",":")))
