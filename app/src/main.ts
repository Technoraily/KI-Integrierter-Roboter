import { mount } from 'svelte'
import '@fontsource/ibm-plex-sans/400.css'
import '@fontsource/ibm-plex-sans/600.css'
import '@fontsource/ibm-plex-mono/400.css'
import './ui/tokens.css'
import './ui/stile.css'
import './ui/stil'
import App from './shell/App.svelte'

const app = mount(App, { target: document.getElementById('app')! })

export default app
