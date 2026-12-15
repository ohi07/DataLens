import { viteSingleFile } from 'vite-plugin-singlefile'
export default ({mode})=>({plugins:mode==='standalone'?[viteSingleFile()]:[]})
