// Self-hosted Renovate settings for .github/workflows/renovate.yaml; the
// repository config is renovate.json5.
const { REGISTRY1_USERNAME, REGISTRY1_PASSWORD } = process.env;
const registry1 = Boolean(REGISTRY1_USERNAME && REGISTRY1_PASSWORD);

module.exports = {
  platform: 'github',
  repositories: [process.env.GITHUB_REPOSITORY],
  onboarding: false,
  requireConfig: 'required',
  gitAuthor: 'Renovate Bot <bot@renovateapp.com>',
  // Optional: Iron Bank lists tags anonymously.
  hostRules: registry1
    ? [{ matchHost: 'registry1.dso.mil', username: REGISTRY1_USERNAME, password: REGISTRY1_PASSWORD }]
    : [],
};
