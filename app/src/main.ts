import { mount } from 'svelte'
import '@fontsource/ibm-plex-sans/400.css'
import '@fontsource/ibm-plex-sans/600.css'
import '@fontsource/ibm-plex-mono/400.css'
// DIN-nahe Schrift für «Typenschild» (DIN 1451-Anmutung, SIL OFL 1.1)
import '@fontsource/barlow/400.css'
import '@fontsource/barlow/500.css'
import '@fontsource/barlow/600.css'
import '@fontsource/barlow/500-italic.css'
import '@fontsource/barlow-condensed/500.css'
import '@fontsource/barlow-condensed/600.css'
import './ui/tokens.css'
import './ui/stile.css'
import './ui/stil'
import App from './shell/App.svelte'

const app = mount(App, { target: document.getElementById('app')! })

export default app
