// Početni podaci iz paketa (03_Podaci). Sve se kasnije mijenja u administraciji.

// Početne usluge za so pure brows. Cijene i trajanja su okvirni dok ih Iva ne potvrdi u administraciji.
export const DEFAULT_SERVICES = [
  { id: 'microblading', category: 'BROWS', name: 'Microblading', description: 'Ručno crtanje obrva dlaka po dlaka, prema obliku lica (zlatni rez). Uključuje konzultacije i dizajn obrva.', price: 400, duration: 150, slot_step: 30 },
  { id: 'korekcija', category: 'BROWS', name: 'Korekcija', description: 'Dorada dlačica i boje kad koža zacijeli, obično mjesec do mjesec i pol nakon prvog tretmana.', price: 100, duration: 90, slot_step: 30 },
  { id: 'osvjezenje', category: 'BROWS', name: 'Osvježenje obrva', description: 'Kad boja izblijedi, osvježe se dlačice i boja.', price: 250, duration: 120, slot_step: 30 },
  { id: 'konzultacije', category: 'FACE', name: 'Konzultacije', description: 'Razgovor i dizajn oblika obrva prije odluke o tretmanu.', price: 0, duration: 30, slot_step: 30 },
];

// Okvirno radno vrijeme dok Iva ne upiše svoje (Postavke → Radno vrijeme)
const day = { open: '09:00', close: '17:00' };

export const DEFAULT_SETTINGS = {
  business: {
    name: 'so pure brows',
    owner: 'Iva Šaravanja',
    address: 'Pobijenih franjevaca 8a',
    // Što se traži na Google karti (naziv mjesta ili koordinate "43.38, 17.59")
    mapQuery: '43.372547, 17.604634', // Ivin salon (pin od Franje, 10. 12. 2026.)
    city: 'Široki Brijeg',
    phone: '063 160 277', // Ivin broj (Franjo, 12. 12. 2026.)
    whatsapp: '',
    email: '',
    instagram: '',
    instagramUrl: '',
    reviewUrl: '',
  },
  // 0 = nedjelja, 1 = ponedjeljak … 6 = subota; null = zatvoreno
  hours: { 0: null, 1: day, 2: day, 3: day, 4: day, 5: day, 6: null },
  rules: {
    minNoticeHours: 12,
    maxDaysAhead: 90,
    cancelHours: 24,
    autoConfirm: false,
    allowMultiple: false,
    bufferMin: 15,
  },
  notify: {
    reminders: true,
    thanks: true,
    dailySummary: true,
  },
  // Dodatne mogućnosti – Iva ih uključuje u Postavkama
  features: {
    push: true, // obavijesti na mobitel
    backup: true, // tjedna sigurnosna kopija na email
    waitlist: true, // lista čekanja
    calendarFeed: false, // termini u kalendaru mobitela
    holidays: false, // praznici se sami blokiraju
    rebook: false, // podsjetnik „vrijeme je za obrve”
    events: false, // upiti za vjenčanja i svečanosti
    vouchers: false, // poklon bonovi
    reviews: false, // recenzije na stranici
    priceList: true, // posebna sekcija s cjenikom (cijene se vide i u rezervaciji)
    sharedSpace: true, // zajednički prostor s drugim salonom (PARTNER_URL, PARTNER_KEY)
  },
  extras: {
    holidays: null, // null = svi s popisa (server/holidays.js)
    rebookDays: { BROWS: 0, FACE: 0 }, // 0 = bez podsjetnika
    depositInfo: '',
    voucherAmounts: [30, 50, 100],
    voucherBankInfo: '', // podaci za uplatu – ne prikazuju se na stranici, kupcu idu WhatsAppom
    voucherMonths: 12,
  },
  meta: {},
};
