export function optionalObjectRouteParts(basePath, path) {
  const escapedBasePath = basePath.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  const match = path.match(new RegExp(`^${escapedBasePath}(?:/([^/]+))?$`))
  return {
    matches: Boolean(match),
    objectId: match?.[1] || '',
  }
}

export function isOptionalObjectPath(basePath, path) {
  return optionalObjectRouteParts(basePath, path).matches
}

export function assetsRouteParts(path) {
  const match = path.match(/^\/assets(?:\/([^/]+))?$/)
  return {
    matches: Boolean(match),
    assetId: match?.[1] || '',
  }
}

export function isAssetsPath(path) {
  return assetsRouteParts(path).matches
}

export function assetModelsRouteParts(path) {
  const match = path.match(/^\/asset-models(?:\/([^/]+))?$/)
  return {
    matches: Boolean(match),
    modelId: match?.[1] || '',
  }
}

export function isAssetModelsPath(path) {
  return assetModelsRouteParts(path).matches
}
