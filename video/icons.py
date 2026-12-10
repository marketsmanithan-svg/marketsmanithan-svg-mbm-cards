NAVY, GOLD = "#12233F", "#E0A92E"
ICONS = {
 "factory": '<path d="M14 100V54l24 14V54l24 14V54l24 14V30h16v70z"/><path d="M14 100h92"/><path class=a d="M34 84h10M58 84h10M82 84h10"/>',
 "car": '<path d="M12 78l8-24c2-6 6-9 12-9h40c6 0 10 3 13 8l10 16c4 1 6 4 6 8v6H12z"/><circle cx="36" cy="88" r="9" fill="#FBF7EC"/><circle cx="86" cy="88" r="9" fill="#FBF7EC"/><path class=a d="M30 58h26V48H36zM62 58h26L80 48H62z"/>',
 "shield": '<path d="M60 12l36 14v30c0 24-16 40-36 50C40 96 24 80 24 56V26z"/><path class=a d="M42 58l12 12 24-26"/>',
 "drone": '<circle cx="60" cy="60" r="12"/><path d="M50 50L24 24M70 50l26-26M50 70L24 96M70 70l26 26"/><path class=a d="M10 24h28M82 24h28M10 96h28M82 96h28"/>',
 "bank": '<path d="M10 44L60 14l50 30z"/><path d="M22 52v36M46 52v36M74 52v36M98 52v36M12 96h96M8 106h104"/><path class=a d="M60 38v0"/><circle class=a cx="60" cy="34" r="5"/>',
 "chart_up": '<path d="M14 14v92h94"/><path class=a d="M26 84l24-26 18 14 32-42"/><path class=a d="M86 30h14v14"/>',
 "chart_down": '<path d="M14 14v92h94"/><path class=a d="M26 34l24 26 18-14 32 42"/><path class=a d="M86 88h14V74"/>',
 "rupee": '<circle cx="60" cy="60" r="46"/><path class=a d="M42 38h38M42 52h38M42 38c26 0 26 28 0 28l30 24"/>',
 "laptop": '<rect x="24" y="26" width="72" height="50" rx="5"/><path d="M10 90h100l-8-14H18z"/><path class=a d="M38 42l12 10-12 10M58 62h20"/>',
 "bolt": '<path d="M68 8L24 68h28l-8 44 52-66H66z"/>',
 "globe": '<circle cx="60" cy="60" r="46"/><ellipse cx="60" cy="60" rx="20" ry="46"/><path class=a d="M14 60h92M22 36h76M22 84h76"/>',
 "building": '<path d="M26 108V22h46v86M72 48h24v60M10 108h100"/><path class=a d="M38 38h8M52 38h8M38 58h8M52 58h8M38 78h8M52 78h8"/>',
 "pill": '<rect x="14" y="40" width="92" height="40" rx="20" transform="rotate(-35 60 60)"/><path class=a d="M44 80l32-40" transform="rotate(0 60 60)"/>',
 'box': '<path d="M60 12l44 22v52L60 108 16 86V34z"/><path d="M16 34l44 22 44-22M60 56v52"/><path class=a d="M38 23l44 22"/>',
}

def icon(name, size, stroke="#12233F", accent="#E0A92E"):
    p = ICONS.get(name, ICONS["building"])
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 120 120" fill="none" stroke="{stroke}" stroke-width="5" '
            f'stroke-linecap="round" stroke-linejoin="round"><style>.a{{stroke:{accent};stroke-width:6}}</style>{p}</svg>')
