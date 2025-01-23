import defaultSettings from '@/settings'

const title = defaultSettings.title || 'CT AI Explain System'

export default function getPageTitle(pageTitle) {
  if (pageTitle) {
    return `${pageTitle} - ${title}`
  }
  return `${title}`
}
