export function filterHospitals(sites, query, status) {
  const term = query.trim().toLowerCase()
  return sites.filter(site =>
    (status === 'all' || status === (site.enabled ? 'enabled' : 'disabled')) &&
    [site.name, site.id].some(value => value.toLowerCase().includes(term)))
}

export function participationCounts(sites) {
  const enabled = sites.filter(site => site.enabled).length
  return { planned: sites.length, enabled, disabled: sites.length - enabled }
}

export function toggleParticipation(sites, id) {
  return sites.map(site => site.id === id ? { ...site, enabled: !site.enabled } : site)
}
