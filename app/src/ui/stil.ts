import type { Stil } from '../viewport/armszene'

// Stil zur Auswahl: ?stil=facette | instrument | werkplan (sonst «ruhig»). Bis zum Entscheid nur zum Vergleichen.
const erlaubt: Stil[] = ['ruhig', 'facette', 'instrument', 'werkplan']
const gewuenscht = new URLSearchParams(location.search).get('stil') as Stil | null
export const stil: Stil = gewuenscht && erlaubt.includes(gewuenscht) ? gewuenscht : 'ruhig'
document.documentElement.dataset.stil = stil
