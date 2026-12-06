import type { Stil } from '../viewport/armszene'

// Stil zur Auswahl: ?stil=facette | instrument | werkplan (sonst «typenschild», seit 06.12.2026 Standard). Bis zum Entscheid nur zum Vergleichen.
const erlaubt: Stil[] = ['typenschild', 'ruhig', 'facette', 'instrument', 'werkplan']
const gewuenscht = new URLSearchParams(location.search).get('stil') as Stil | null
export const stil: Stil = gewuenscht && erlaubt.includes(gewuenscht) ? gewuenscht : 'typenschild'
document.documentElement.dataset.stil = stil
