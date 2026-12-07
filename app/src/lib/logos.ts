/**
 * Institution logo map: slug -> stable image URL.
 *
 * Rules for URLs:
 *  - Prefer Wikipedia/Wikimedia Commons SVG/PNG (permanent, no auth required).
 *  - Prefer official *.edu.bd or *.gov.bd domains.
 *  - Avoid Facebook CDN (requires session cookies) and LinkedIn CDN (expires).
 *
 * If a logo is unavailable, the UI falls back to an initials badge —
 * see getInstitutionDetails() in scholars/page.tsx.
 */
export const INSTITUTE_LOGOS: Record<string, string> = {
  // ── Ag Universities ──────────────────────────────────────────────────
  bau: "https://upload.wikimedia.org/wikipedia/en/a/a2/Bangladesh_Agriculture_University_logo.svg",
  gau: "https://gauic.gau.edu.bd/images/Gau-logo.png",
  sher_e_bangla:
    "https://upload.wikimedia.org/wikipedia/en/d/d5/Sher-e-Bangla_Agricultural_University_Logo.png",
  sylhet_agri:
    "https://upload.wikimedia.org/wikipedia/en/3/3d/StAU_logo_main.jpeg",
  cvasu:
    "https://upload.wikimedia.org/wikipedia/en/6/6f/Chittagong_Veterinary_and_Animal_Sciences_University_logo.png",
  khulna_agri:
    "https://administration.kau.ac.bd/storage/editor/dweRPWcCOvjgIahj1Paj.webp",
  habiganj_agri:
    "https://upload.wikimedia.org/wikipedia/commons/e/e9/Habiganj_Agricultural_University_logo.png",
  iubat:
    "https://iubat.edu/wp-content/uploads/2019/01/Iubat-logo-300x263.png",
  pstu: "https://upload.wikimedia.org/wikipedia/en/5/52/Patuakhali_Science_and_Technology_University_logo.png",
  kurigram_agri:
    "https://upload.wikimedia.org/wikipedia/commons/e/e9/Habiganj_Agricultural_University_logo.png", // closest available; update when official URL is known
  exim_bank_agri:
    "https://www.eximbankbd.com/public/images/eximbank-logo.png",

  // ── Government Research Institutes ───────────────────────────────────
  barc: "https://barc.gov.bd/sites/default/files/files/barc.gov.bd/logo/barc-logo.png",
  bari: "https://bari.gov.bd/sites/default/files/files/bari.gov.bd/logo/bari_logo.png",
  brri: "https://ral.brri.gov.bd/assets/img/brri_logo.png",
  bjri: "https://upload.wikimedia.org/wikipedia/bn/e/ea/%E0%A6%AC%E0%A6%BE%E0%A6%82%E0%A6%B2%E0%A6%BE%E0%A6%A6%E0%A7%87%E0%A6%B6_%E0%A6%AA%E0%A6%BE%E0%A6%9F_%E0%A6%97%E0%A6%AC%E0%A7%87%E0%A6%B7%E0%A6%A3%E0%A6%BE_%E0%A6%87%E0%A6%A8%E0%A6%B8%E0%A7%8D%E0%A6%9F%E0%A6%BF%E0%A6%9F%E0%A6%BF%E0%A6%89%E0%A6%9F%E0%A7%87%E0%A6%B0_%E0%A6%B2%E0%A7%8B%E0%A6%97%E0%A7%8B.png",
  bina: "https://bina.gov.bd/sites/default/files/files/bina.gov.bd/logo/bina_logo.png",
  bsri: "https://bsri.teletalk.com.bd/images/bsri_logo.png",
  srdi: "https://srdi.gov.bd/sites/default/files/files/srdi.gov.bd/logo/srdi-logo.png",
  blri: "https://blri.gov.bd/sites/default/files/files/blri.gov.bd/logo/blri-logo.png",
  bwmri:
    "https://bwmri.teletalk.com.bd/images/logo_right.png",
  bfri_fish:
    "https://bfri.gov.bd/sites/default/files/files/bfri.gov.bd/logo/bfri_logo.png",
  btri: "https://btri.gov.bd/sites/default/files/files/btri.gov.bd/logo/btri-logo.png",
  bfri_forest:
    "https://bfri.gov.bd/sites/default/files/files/bfri.gov.bd/logo/bfri_forest_logo.png",

  // ── Additional institutions (extend as new slugs appear) ─────────────
  bsmrau:
    "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/BSMRAU_Logo.svg/320px-BSMRAU_Logo.svg.png",
};
