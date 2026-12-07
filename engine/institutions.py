"""
engine/institutions.py
======================
Central registry of all Bangladesh agricultural universities and research institutes.
"""

INSTITUTIONS = [
    # ─── Legacy/Default ──────────────────────────────────────────────
    {
        "slug": "bau",
        "name": "Bangladesh Agricultural University",
        "ror": "03k5zb271",
        "type": "ror"
    },

    # ─── New Agricultural Universities ───────────────────────────────
    {
        "slug": "gau",
        "name": "Gazipur Agricultural University (GAU)",
        "ror": "04tgrx733",
        "type": "ror"
    },
    {
        "slug": "sher_e_bangla",
        "name": "Sher-e-Bangla Agricultural University",
        "ror": "03ht0cf17",
        "type": "ror"
    },
    {
        "slug": "sylhet_agri",
        "name": "Sylhet Agricultural University",
        "ror": "000n1k313",
        "type": "ror"
    },
    {
        "slug": "cvasu",
        "name": "Chattogram Veterinary and Animal Sciences University",
        "ror": "045v4z873",
        "type": "ror"
    },
    {
        "slug": "khulna_agri",
        "name": "Khulna Agricultural University",
        "ror": "03qq7c889",
        "type": "ror"
    },
    {
        "slug": "habiganj_agri",
        "name": "Habiganj Agricultural University",
        "ror": "058e0mz85",
        "type": "ror"
    },
    {
        "slug": "iubat",
        "name": "International University of Business Agriculture and Technology",
        "ror": "02m32cr13",
        "type": "ror",
        "topics_only": True
    },
    {
        "slug": "pstu",
        "name": "Patuakhali Science and Technology University",
        "ror": "03m50n726",
        "type": "ror",
        "topics_only": True
    },
    {
        "slug": "kurigram_agri",
        "name": "Kurigram Agricultural University",
        "query": "Kurigram Agricultural University",
        "type": "raw_affiliation"
    },
    {
        "slug": "exim_bank_agri",
        "name": "EXIM Bank Agricultural University Bangladesh",
        "query": "EXIM Bank Agricultural University",
        "type": "raw_affiliation"
    },

    # ─── Agricultural Research Institutes ────────────────────────────
    {
        "slug": "barc",
        "name": "Bangladesh Agricultural Research Council",
        "query": "Bangladesh Agricultural Research Council",
        "type": "raw_affiliation"
    },
    {
        "slug": "bari",
        "name": "Bangladesh Agricultural Research Institute",
        "ror": "01n09m616",
        "type": "ror"
    },
    {
        "slug": "brri",
        "name": "Bangladesh Rice Research Institute",
        "ror": "01zmzpt10",
        "type": "ror"
    },
    {
        "slug": "bjri",
        "name": "Bangladesh Jute Research Institute",
        "ror": "00prhpp43",
        "type": "ror"
    },
    {
        "slug": "bina",
        "name": "Bangladesh Institute of Nuclear Agriculture",
        "query": "Bangladesh Institute of Nuclear Agriculture",
        "type": "raw_affiliation"
    },
    {
        "slug": "bwmri",
        "name": "Bangladesh Wheat and Maize Research Institute",
        "ror": "00bjpkw56",
        "type": "ror"
    },
    {
        "slug": "bsri",
        "name": "Bangladesh Sugarcrop Research Institute",
        "ror": "02n2s1h08",
        "type": "ror"
    },
    {
        "slug": "srdi",
        "name": "Soil Resource Development Institute",
        "query": "Soil Resource Development Institute",
        "type": "raw_affiliation"
    },
    {
        "slug": "blri",
        "name": "Bangladesh Livestock Research Institute",
        "ror": "00v57z525",
        "type": "ror"
    },
    {
        "slug": "bfri_fish",
        "name": "Bangladesh Fisheries Research Institute",
        "ror": "02dw1n083",
        "type": "ror"
    },
    {
        "slug": "btri",
        "name": "Bangladesh Tea Research Institute",
        "query": "Bangladesh Tea Research Institute",
        "type": "raw_affiliation"
    },
    {
        "slug": "bfri_forest",
        "name": "Bangladesh Forest Research Institute",
        "query": "Bangladesh Forest Research Institute",
        "type": "raw_affiliation"
    }
]

def get_institution(slug: str) -> dict:
    for inst in INSTITUTIONS:
        if inst["slug"] == slug:
            return inst
    raise ValueError(f"Institution slug '{slug}' not found in registry.")
