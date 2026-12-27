import { render } from 'preact';
import './styles/tokens.css';
import './styles/base.css';
import { applyTheme, themeSignal } from './lib/theme';
import { App } from './app';

applyTheme(themeSignal.value);
render(<App />, document.getElementById('app')!);
