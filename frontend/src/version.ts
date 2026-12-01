import pkg from '../package.json'

/** 应用版本号来自 package.json，避免界面上的版本与实际构建脱节。 */
export const APP_VERSION = `v${pkg.version}`
