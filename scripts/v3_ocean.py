"""Approximate receiving ocean of a river mouth from its coordinates (hand-drawn rules, IHO-style).

Marginal seas belong to their ocean: Mediterranean/Black Sea -> Atlantic; Red Sea/Persian Gulf -> Indian;
South China, Java, Celebes, Sulu, Banda seas -> Pacific; Malacca Strait, Arafura/Timor -> Indian; Caspian separate.
Checked by eye against the outlet map; boundary outlets (Malay peninsula, Sumatra, Java, Central America) are approximate.
"""

def ocean(lon, lat):
    # closed basin
    if 46.5 <= lon <= 55.5 and 36 <= lat <= 47.5:
        return 'Caspian'
    # Americas
    if -170 <= lon <= -30:
        if lat > 66:
            return 'Arctic'
        if 51 <= lat <= 66 and -96 <= lon <= -75:
            return 'Arctic'  # Hudson Bay
        if lat >= 32:
            return 'Pacific' if lon < -115 else 'Atlantic'
        if lat >= 17.5:
            return 'Pacific' if lon < -105 else 'Atlantic'
        if lat >= 7.5:  # Mexico south, Central America, Colombia/Venezuela north
            if lon < -92:
                return 'Pacific'
            if lon < -86:
                return 'Pacific' if lat < 14.6 else 'Atlantic'
            if lon < -83.75:
                return 'Pacific' if lat < 11.2 else 'Atlantic'
            if lon < -77.6:
                return 'Pacific' if lat < 8.95 else 'Atlantic'
            return 'Atlantic'
        if lat >= -18:
            return 'Pacific' if lon < -68 else 'Atlantic'
        return 'Pacific' if lon < -69.5 else 'Atlantic'
    # Asia / Oceania east of 90E (and dateline wrap)
    if lon >= 90 or lon < -170:
        if lat > 66:
            return 'Arctic'
        if lat > 1.2 and lon < 110:  # mainland SE Asia and Malay peninsula
            if lon < 98.5:
                return 'Indian'
            if lat >= 11:
                return 'Indian' if (lon < 99.3 and lat < 17) else 'Pacific'
            if lat >= 7.6:
                return 'Indian' if lon < 99.0 else 'Pacific'
            if lat >= 6.4:
                return 'Indian' if lon < 100.2 else 'Pacific'
            if lon < 104.5 and lon > 99:  # Malay peninsula
                return 'Indian' if lon < 100.8 + (6.4 - lat) * 0.55 else 'Pacific'
            if lon <= 99:
                return 'Indian'
            return 'Pacific'
        if 95 <= lon < 106.2 and -6.2 <= lat <= 1.2:  # Sumatra
            return 'Pacific' if (lon > 103.2 and lat < 1.5) else 'Indian'
        if 90 <= lon < 95:
            return 'Indian'
        if 105 <= lon < 114.4 and -9 <= lat <= -5.5:  # Java
            return 'Indian' if lat < -6.85 - 0.12 * (lon - 106) else 'Pacific'
        if 114.4 <= lon < 127 and -11.5 <= lat <= -7.8:  # Bali, Lesser Sunda, Timor
            return 'Indian' if lat < -8.55 else 'Pacific'
        if 112 <= lon <= 155 and lat < -10.5:  # Australia
            if lon > 147.5 or (lon > 142.5 and lat > -37.5):
                return 'Pacific'
            return 'Indian'
        if 130 <= lon < 141.5 and -11 <= lat < -5:  # south New Guinea, Arafura
            return 'Indian'
        return 'Pacific'
    # Europe / Africa / West and South Asia
    if lat > 66 and lon > 25:
        return 'Arctic'
    if lat > 63.5 and lon > 32:
        return 'Arctic'  # White Sea
    if lon > 32 and lat < 30.5:
        return 'Indian'
    if lon > 20 and lat < -25:
        return 'Indian'
    if 60 <= lon < 90:
        return 'Indian'
    return 'Atlantic'

