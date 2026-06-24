import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vitepress'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const versionPath = path.resolve(__dirname, '../../VERSIONS')
const appVersion = fs.existsSync(versionPath)
  ? fs.readFileSync(versionPath, 'utf8').trim()
  : process.env.APP_VERSION || '0.0.0'

export default defineConfig({
  title: 'Nexus Docs',
  description: 'Documentation for Nexus by McGuire Technology.',
  themeConfig: {
    footer: {
      message: appVersion,
    },
    nav: [
      { text: 'Guide', link: '/guide/getting-started' },
      { text: 'Projects', link: '/projects/backend' },
      { text: 'Changelog', link: '/changelog/' },
      { text: appVersion, link: '/changelog/' },
      { text: 'Sign in', link: 'http://app.localhost/signin' }
    ],
    sidebar: [
      {
        text: 'Guide',
        items: [
          { text: 'Getting Started', link: '/guide/getting-started' }
        ]
      },
      {
        text: 'Projects',
        items: [
          { text: 'Backend', link: '/projects/backend' },
          { text: 'Frontend', link: '/projects/frontend' }
        ]
      },
      {
        text: 'Backlog',
        items: [
          { text: 'Overview', link: '/backlog/' }
        ]
      },
      {
        text: 'Changelog',
        items: [
          { text: 'Overview', link: '/changelog/' },
          { text: '26.6.5', link: '/changelog/26.6.5' },
          { text: '26.6.4', link: '/changelog/26.6.4' },
          { text: '26.6.3', link: '/changelog/26.6.3' },
          { text: '26.6.2', link: '/changelog/26.6.2' },
          { text: '26.6.1', link: '/changelog/26.6.1' },
          { text: '26.6.0', link: '/changelog/26.6.0' }
        ]
      }
    ],
    socialLinks: []
  }
})
