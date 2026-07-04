import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vitepress'
import { withMermaid } from 'vitepress-plugin-mermaid'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const versionPath = path.resolve(__dirname, '../../VERSION')
const appVersion = fs.existsSync(versionPath)
  ? fs.readFileSync(versionPath, 'utf8').trim()
  : process.env.APP_VERSION || '0.0.0'
const docsRepoUrl = (process.env.DOCS_REPO_URL || '').replace(/\/$/, '')
const docsRepoBranch = process.env.DOCS_REPO_BRANCH || 'main'
const hasDocsRepo = docsRepoUrl.length > 0

export default withMermaid(defineConfig({
  title: 'Nexus',
  description: 'Nexus by McGuire Technology: operations intelligence for assets, locations, and people.',
  lastUpdated: true,
  mermaid: {},
  themeConfig: {
    lastUpdatedText: 'Last updated',
    editLink: hasDocsRepo
      ? {
          pattern: `${docsRepoUrl}/edit/${docsRepoBranch}/docs/:path`,
          text: 'Edit this page on GitHub',
        }
      : undefined,
    footer: {
      message: 'Nexus by McGuire Technology',
      copyright: `Version ${appVersion}`,
    },
    nav: [
      { text: 'Product', link: '/' },
      { text: 'Data Platform', link: '/dataplatform/' },
      { text: 'Getting Started', link: '/guide/getting-started' },
      { text: 'Modules', link: '/projects/backend' },
      { text: 'Dev', link: '/dev/' },
      { text: 'Changelog', link: '/changelog/' },
      { text: 'Backlog', link: '/backlog/' },
      { text: appVersion, link: '/changelog/' },
      { text: 'Sign in to Nexus', link: 'http://app.localhost/signin' }
    ],
    sidebar: [
      {
        text: 'Data Platform',
        items: [
          { text: 'Overview', link: '/dataplatform/' },
          { text: 'Platform Overview', link: '/dataplatform/platform/overview' },
          { text: 'Stories', link: '/dataplatform/stories/' }
        ]
      },
      {
        text: 'Guide',
        items: [
          { text: 'Getting Started', link: '/guide/getting-started' },
          { text: 'Production Secrets', link: '/guide/production-secrets' }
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
        text: 'Dev',
        items: [
          { text: 'Overview', link: '/dev/' },
          { text: 'Schema Hub', link: '/dev/schema' },
          { text: 'Users', link: '/dev/schema/users' },
          { text: 'Tenants', link: '/dev/schema/tenants' },
          { text: 'Work', link: '/dev/schema/work' },
          { text: 'Census', link: '/dev/schema/census' },
          { text: 'Locations', link: '/dev/schema/locations' },
          { text: 'Assets', link: '/dev/schema/assets' },
          { text: 'Work', link: '/dev/schema/work' },
          { text: 'Service', link: '/dev/schema/service' }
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
          { text: '26.7.3', link: '/changelog/26.7.3' },
          { text: '26.7.2', link: '/changelog/26.7.2' },
          { text: '26.7.1', link: '/changelog/26.7.1' },
          { text: '26.6.10', link: '/changelog/26.6.10' },
          { text: '26.6.9', link: '/changelog/26.6.9' },
          { text: '26.6.8', link: '/changelog/26.6.8' },
          { text: '26.6.7', link: '/changelog/26.6.7' },
          { text: '26.6.6', link: '/changelog/26.6.6' },
          { text: '26.6.5', link: '/changelog/26.6.5' },
          { text: '26.6.4', link: '/changelog/26.6.4' },
          { text: '26.6.3', link: '/changelog/26.6.3' },
          { text: '26.6.2', link: '/changelog/26.6.2' },
          { text: '26.6.1', link: '/changelog/26.6.1' },
          { text: '26.6.0', link: '/changelog/26.6.0' }
        ]
      }
    ],
    socialLinks: hasDocsRepo ? [{ icon: 'github', link: docsRepoUrl }] : []
  }
}))
