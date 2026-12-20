// Contributor agreement check (CLA.md), run by .github/workflows/cla.yml (after cla-trigger.yml, or on a comment).
//
// For each pull request: every author of its commits (and the person who opened it) must have signed CLA.md, by
// posting the sentence below as a comment on a pull request. Signatures are kept in the branch "cla-signatures"
// (signatures.json). The result is the commit status "cla" on the head commit of the pull request.
// Maintainers (write access) and bots do not sign. This script never runs code from the pull request.

const PHRASE = 'I have read the wallwatch CLA and I agree to it.';
const BRANCH = 'cla-signatures';
const FILE = 'signatures.json';
const MARK = '<!-- wallwatch-cla -->';

const norm = s => (s || '').trim().replace(/\s+/g, ' ').replace(/\.$/, '').toLowerCase();

module.exports = async ({ github, context, core }) => {
  const { owner, repo } = context.repo;
  let number;
  if (context.eventName === 'workflow_run') {
    // Started by the workflow "cla-trigger" (event pull_request, no rights). For a fork, workflow_run.pull_requests is
    // empty: find the open pull request whose head is the commit that was checked.
    const run = context.payload.workflow_run;
    const listed = (run.pull_requests || []).find(p => p.head && p.head.sha === run.head_sha);
    if (listed) number = listed.number;
    else {
      const open = await github.paginate(github.rest.pulls.list, { owner, repo, state: 'open', per_page: 100 });
      const pr = open.find(p => p.head.sha === run.head_sha);
      if (!pr) return;
      number = pr.number;
    }
  }
  else if (context.eventName === 'issue_comment' && context.payload.issue.pull_request) number = context.payload.issue.number;
  else return;

  const pr = (await github.rest.pulls.get({ owner, repo, pull_number: number })).data;
  if (pr.state !== 'open') return;
  const claUrl = `https://github.com/${owner}/${repo}/blob/${pr.base.ref}/CLA.md`;
  const version = (await github.rest.repos.getContent({ owner, repo, path: 'CLA.md', ref: pr.base.ref })).data.sha;

  // Who must sign: the person who opened the pull request and every commit author.
  const people = new Map();
  const unlinked = [];
  people.set(pr.user.id, pr.user);
  const commits = await github.paginate(github.rest.pulls.listCommits, { owner, repo, pull_number: number, per_page: 100 });
  for (const c of commits) {
    if (c.author && c.author.id) people.set(c.author.id, c.author);
    else unlinked.push(c.sha.slice(0, 7));
  }
  const exempt = async u => {
    if (u.type === 'Bot') return true;
    try {
      const p = (await github.rest.repos.getCollaboratorPermissionLevel({ owner, repo, username: u.login })).data.permission;
      return p === 'admin' || p === 'write' || p === 'maintain';
    } catch (e) { return false; }
  };
  const signers = [];
  for (const u of people.values()) if (!(await exempt(u))) signers.push(u);

  // Signatures already recorded.
  const load = async () => {
    try {
      const f = (await github.rest.repos.getContent({ owner, repo, path: FILE, ref: BRANCH })).data;
      return { sha: f.sha, list: JSON.parse(Buffer.from(f.content, 'base64').toString('utf8')).signatures || [] };
    } catch (e) {
      if (e.status === 404) return { sha: undefined, list: [] };
      throw e;
    }
  };
  let { sha, list } = await load();
  const signed = id => list.some(s => s.id === id);

  // A new signature, posted as a comment by someone who must sign.
  if (context.eventName === 'issue_comment') {
    const c = context.payload.comment;
    const who = signers.find(u => u.id === c.user.id);
    if (norm(c.body) === norm(PHRASE) && who && !signed(who.id)) {
      for (let attempt = 0; attempt < 3; attempt++) {
        list.push({ login: c.user.login, id: c.user.id, date: c.created_at, pull_request: number,
                    comment: c.html_url, cla_version: version });
        const content = Buffer.from(JSON.stringify({ signatures: list }, null, 2) + '\n').toString('base64');
        try {
          await github.rest.repos.createOrUpdateFileContents({ owner, repo, path: FILE, branch: BRANCH, sha, content,
            message: `CLA signed by ${c.user.login} (pull request #${number})` });
          break;
        } catch (e) {
          if (e.status !== 409 || attempt === 2) throw e;
          ({ sha, list } = await load());           // someone else signed at the same time: reload and retry
          if (signed(who.id)) break;
        }
      }
    }
  }

  const missing = signers.filter(u => !signed(u.id));
  const ok = missing.length === 0 && unlinked.length === 0;
  await github.rest.repos.createCommitStatus({ owner, repo, sha: pr.head.sha, context: 'cla', target_url: claUrl,
    state: ok ? 'success' : 'failure',
    description: ok ? 'Contributor agreement signed' : 'Contributor agreement not signed yet' });

  // One comment per pull request, updated in place; none for maintainers alone.
  const comments = await github.paginate(github.rest.issues.listComments, { owner, repo, issue_number: number, per_page: 100 });
  const mine = comments.find(c => c.user.type === 'Bot' && (c.body || '').startsWith(MARK));
  let body;
  if (ok) {
    if (!mine) return;
    body = `${MARK}\nThank you: every author of this pull request has signed the [contributor agreement](${claUrl}).`;
  } else {
    body = `${MARK}\nThank you for this pull request. Before it can be reviewed, every author must sign the ` +
      `[contributor agreement](${claUrl}) (CLA): read it, then post this comment, exactly:\n\n` +
      '```\n' + PHRASE + '\n```\n';
    if (missing.length) body += `\nStill to sign: ${missing.map(u => '@' + u.login).join(', ')}.\n`;
    if (unlinked.length) body += `\nThese commits are not linked to a GitHub account: ${unlinked.join(', ')}. ` +
      'Add the commit e-mail address to your GitHub account, or amend the commits, then push again.\n';
  }
  if (mine) { if (mine.body !== body) await github.rest.issues.updateComment({ owner, repo, comment_id: mine.id, body }); }
  else await github.rest.issues.createComment({ owner, repo, issue_number: number, body });
  core.info(ok ? 'CLA: signed' : `CLA: missing ${missing.map(u => u.login).join(', ')} unlinked ${unlinked.join(', ')}`);
};
