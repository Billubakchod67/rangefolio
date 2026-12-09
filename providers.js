// Provider output is catalog data only. Live adapters must normalize locally first.
export function snapshot(provider, knownIds) {
  const value = provider.read();
  if (!value || Object.keys(value).sort().join(",") !== "items,version" || value.version !== 1 ||
      !Array.isArray(value.items) || value.items.length > 2000 ||
      !value.items.every(id => typeof id === "string" && knownIds.has(id))) {
    throw new Error("Unsupported inventory snapshot");
  }
  return {version: 1, items: [...new Set(value.items)]};
}
export class SnapshotFile {
  constructor(text) { this.text = text; }
  read() { return JSON.parse(this.text); }
}
