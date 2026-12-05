// ============================================================
// CADMIES — Main Application (v5)
// ============================================================

document.addEventListener('DOMContentLoaded', function() {

    // ---------- SPLASH SCREEN ----------
    const splash = document.getElementById('splash-overlay');
    const app = document.getElementById('app');

    setTimeout(() => {
        splash.classList.add('hidden');
        app.classList.remove('hidden');
    }, 8500);

    // ---------- NAVIGATION ----------
    const pages = {
        dashboard: document.getElementById('page-dashboard'),
        mistral: document.getElementById('page-mistral'),
        browse: document.getElementById('page-browse'),
        add: document.getElementById('page-add'),
        map: document.getElementById('page-map'),
        domains: document.getElementById('page-domains')
    };

    let currentPage = 'dashboard';

    function showPage(pageId, opts) {
        opts = opts || {};
        Object.values(pages).forEach(p => p.classList.remove('active'));
        if (pages[pageId]) pages[pageId].classList.add('active');
        window.scrollTo(0, 0);
        currentPage = pageId;
        // History integration: in-app buttons push; browser back/forward replays.
        if (!opts.silent) {
            const target = pageId === 'dashboard' ? '#' : '#' + pageId;
            if (location.hash !== target) {
                history.pushState({ page: pageId }, '', target);
            }
        }
        // In-page back buttons return to where the visitor actually came from
        document.querySelectorAll('.back-btn').forEach(btn => {
            if (opts.from) btn.dataset.from = opts.from;
            const lbl = btn.querySelector('span');
            if (lbl) lbl.textContent = (opts.from === 'dashboard') ? 'Dashboard' : 'Back';
        });
    }

    document.querySelectorAll('[data-page]').forEach(el => {
        el.addEventListener('click', () => {
            const page = el.dataset.page;
            if (page && pages[page]) showPage(page, { from: currentPage });
        });
    });

    // Browser back/forward: replay recorded page states
    window.addEventListener('popstate', function (e) {
        const state = e.state || {};
        let target = state.page;
        if (!target) {
            const h = (location.hash || '').replace('#', '');
            target = pages[h] ? h : 'dashboard';
        }
        Object.values(pages).forEach(p => p.classList.remove('active'));
        if (pages[target]) pages[target].classList.add('active');
        currentPage = target;
        window.scrollTo(0, 0);
    });

    // Deep-link support: opening #browse lands directly on browse
    window.addEventListener('load', function () {
        const h = (location.hash || '').replace('#', '');
        if (h && pages[h]) showPage(h, { silent: true });
    });

    // ---------- STAT CARDS: navigational ----------
    function wireStatCards() {
        document.querySelectorAll('.stat-card[data-stat]').forEach(card => {
            card.style.cursor = 'pointer';
            card.addEventListener('click', () => {
                const stat = card.dataset.stat;
                if (stat === 'concepts') showPage('browse');
                else if (stat === 'relationships') { window.location.href = 'mycelium_map.html'; }
                else if (stat === 'domains') showPage('domains');
            });
        });
    }
    wireStatCards();

    // ---------- CONCEPT DATA ----------
    let conceptsData = [];
    let domainCounts = {};
    let browseFilter = 'all';
    let browseSearchTerm = '';

    // CANONICAL 15 DOMAINS
    const canonicalDomains = [
        "Physics", "Philosophy", "Biology", "Mathematics", "Consciousness",
        "Chemistry", "Ethics", "Computer Science", "Psychology", "Spirituality",
        "Neuroscience", "Sociology", "Economics", "Ecology", "Medicine"
    ];

    async function loadConcepts() {
        try {
            const res = await fetch('concepts.json');
            if (!res.ok) throw new Error('Failed to load concepts');
            const data = await res.json();

            if (data['@graph']) {
                conceptsData = data['@graph'];
            } else if (Array.isArray(data)) {
                conceptsData = data;
            } else {
                conceptsData = [data];
            }

            domainCounts = {};
            conceptsData.forEach(c => {
                const d = c.canonical_domain || c.domain || 'Unknown';
                domainCounts[d] = (domainCounts[d] || 0) + 1;
            });

            // Update stats
            document.getElementById('stat-concepts').textContent = conceptsData.length;
            document.getElementById('stat-domains').textContent = Object.keys(domainCounts).length;

            let relCount = 0;
            conceptsData.forEach(c => {
                if (c.relationships) {
                    Object.values(c.relationships).forEach(arr => {
                        if (Array.isArray(arr)) relCount += arr.length;
                    });
                }
            });
            document.getElementById('stat-relationships').textContent = relCount;

            document.getElementById('browse-count').textContent =
                `${conceptsData.length} concepts in the mycelium`;

            // Build domain filters
            buildDomainFilters('browse-filters', 'browse-grid');

            // Render Browse grid
            renderBrowseConcepts();

            // Build domain list for dropdown
            buildDomainList();
    renderDomainsGrid();

            // Check map status
            checkMapStatus();

        } catch (err) {
            console.error('Error loading concepts:', err);
            document.getElementById('browse-count').textContent = 'Failed to load concepts';
            document.getElementById('stat-concepts').textContent = '?';
            document.getElementById('stat-domains').textContent = '?';
            document.getElementById('stat-relationships').textContent = '?';
            document.getElementById('browse-grid').innerHTML =
                '<p class="empty-text">Could not load concept data.</p>';
        }
    }

    // ---------- DOMAIN FILTERS ----------
    function buildDomainFilters(containerId, gridId) {
        const container = document.getElementById(containerId);
        if (!container) return;
        container.innerHTML = '';

        const allBtn = document.createElement('button');
        allBtn.className = 'filter-btn active';
        allBtn.dataset.filter = 'all';
        allBtn.textContent = `All (${conceptsData.length})`;
        allBtn.addEventListener('click', () => {
            container.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            allBtn.classList.add('active');
            renderBrowseConcepts('all');
        });
        container.appendChild(allBtn);

        const existingCanonical = canonicalDomains.filter(d => domainCounts[d] > 0);

        existingCanonical.forEach(domain => {
            const btn = document.createElement('button');
            btn.className = 'filter-btn';
            btn.dataset.filter = domain;
            btn.textContent = `${domain} (${domainCounts[domain]})`;
            btn.addEventListener('click', () => {
                container.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                renderBrowseConcepts(domain);
            });
            container.appendChild(btn);
        });
    }

    // ---------- BROWSE CONCEPTS (Expandable Cards) ----------
    // jump to a concept book: reset filters, search its id, open its card
    function jumpToConcept(conceptId) {
        if (!conceptId) return;
        showPage('browse');
        const searchEl = document.getElementById('browse-search');
        if (searchEl) searchEl.value = '';
        document.getElementById('browse-filters').querySelectorAll('.filter-btn').forEach(b => {
            b.classList.toggle('active', b.dataset.filter === 'all');
        });
        browseFilter = 'all';
        renderBrowseConcepts('all', '');
        // find the card and expand it, scrolling into view
        const target = document.querySelector(`.concept-card[data-concept-id="${CSS.escape(conceptId)}"]`);
        if (target) {
            document.querySelectorAll('.concept-card.expanded').forEach(c => c.classList.remove('expanded'));
            target.classList.add('expanded');
            target.scrollIntoView({ behavior: 'smooth', block: 'center' });
        } else {
            // not on this page-load batch: search by title via the data
            const c = conceptsData.find(x => (x.human_id || x.id) === conceptId);
            if (c && c.name) {
                const se = document.getElementById('browse-search');
                if (se) { se.value = c.name; renderBrowseConcepts('all', c.name); }
            }
        }
    }

    function copyText(t) {
        if (navigator.clipboard && navigator.clipboard.writeText) {
            return navigator.clipboard.writeText(t).then(() => true).catch(() => fallbackCopy(t));
        }
        return Promise.resolve(fallbackCopy(t));
    }
    function fallbackCopy(t) {
        try {
            const ta = document.createElement('textarea');
            ta.value = t; ta.style.position = 'fixed'; ta.style.opacity = '0';
            document.body.appendChild(ta); ta.select();
            document.execCommand('copy'); document.body.removeChild(ta);
            return true;
        } catch (e) { return false; }
    }

    function renderBrowseConcepts(filter, search) {
        filter = filter || browseFilter;
        search = (search !== undefined) ? search : browseSearchTerm;
        browseFilter = filter;
        browseSearchTerm = search;

        const grid = document.getElementById('browse-grid');
        let filtered = conceptsData;

        if (filter !== 'all') {
            filtered = filtered.filter(c =>
                (c.canonical_domain || c.domain) === filter
            );
        }
        if (search && search.trim()) {
            const term = search.toLowerCase().trim();
            filtered = filtered.filter(c => {
                const title = (c.name || c.title || '').toLowerCase();
                const def = (c.description || c.definition || '').toLowerCase();
                const id = (c.human_id || c.id || '').toLowerCase();
                return title.includes(term) || def.includes(term) || id.includes(term);
            });
        }

        if (filtered.length === 0) {
            grid.innerHTML = '<p class="empty-text">No concepts match your criteria.</p>';
            return;
        }

        let html = '';
        filtered.forEach(c => {
            const title = c.name || c.title || 'Untitled';
            const domain = c.canonical_domain || c.domain || 'Unknown';
            const rawDomain = c.domain || domain;
            const def = c.description || c.definition || 'No definition available.';
            const id = c.human_id || c.id || '';
            const cid = c.termCode || c.cid || '';

            // Relationships
            const rels = c.relationships || {};
            const relLabels = {
                builds_upon: 'Builds Upon',
                related_to: 'Related To',
                specializes: 'Specializes',
                contradicts: 'Contradicts'
            };
            let relHtml = '';
            for (const [key, label] of Object.entries(relLabels)) {
                const items = rels[key] || [];
                if (items.length > 0) {
                    const tags = items.map(item => {
                        const relTitle = item.title || item.id || item;
                        const relId = item.id || '';
                        return `<span class="rel-tag rel-${key}" data-target-id="${escapeHtml(relId)}" title="Open this book">${escapeHtml(relTitle)}</span>`;
                    }).join('');
                    relHtml += `<div class="rel-group"><strong>${label}:</strong> ${tags}</div>`;
                }
            }

            // Extras
            let extrasHtml = '';
            if (c.extra) {
                if (c.extra.insight) {
                    extrasHtml += `<div class="extra-section"><strong>Core Insight:</strong> ${escapeHtml(c.extra.insight)}</div>`;
                }
                if (c.extra.poetic_version) {
                    extrasHtml += `<div class="extra-section poetic"><strong>Poetic Version:</strong><blockquote>${escapeHtml(c.extra.poetic_version)}</blockquote></div>`;
                }
                if (c.extra.mantra) {
                    extrasHtml += `<div class="extra-section mantra"><strong>Mantra:</strong> <em>"${escapeHtml(c.extra.mantra)}"</em></div>`;
                }
            }

            html += `
                <article class="concept-card" data-domain="${escapeHtml(domain)}" data-raw-domain="${escapeHtml(rawDomain)}" data-concept-id="${escapeHtml(id)}" data-search="${escapeHtml(title.toLowerCase())} ${escapeHtml(domain.toLowerCase())} ${escapeHtml(id.toLowerCase())}">
                    <div class="card-header">
                        <span class="domain-badge">${escapeHtml(domain)}</span>
                        <h4>${escapeHtml(title)}</h4>
                        <span class="card-cid-closed">${escapeHtml(cid || '')}</span>
                        <span class="expand-hint">Click to open the book ↓</span>
                    </div>
                    <div class="card-detail">
                        <div class="card-detail-inner">
                            <div class="definition-full">
                                <p>${escapeHtml(def)}</p>
                            </div>
                            ${extrasHtml}
                            <div class="relationships">
                                <h5>Relationships</h5>
                                ${relHtml || '<p class="no-rels">No relationships recorded yet.</p>'}
                            </div>
                            ${cid ? `<div class="cid-box"><strong>CID</strong> <code title="Click to copy">${escapeHtml(cid)}</code> <span class="copied-flag">· copied</span></div>` : ''}
                        </div>
                    </div>
                </article>
            `;
        });

        grid.innerHTML = html;

        // === BOOK INTERACTIONS (delegated, survives re-render) ===
        // open/close: one book at a time
        grid.querySelectorAll('.card-header').forEach(header => {
            header.addEventListener('click', () => {
                const card = header.parentElement;
                const wasExpanded = card.classList.contains('expanded');
                grid.querySelectorAll('.concept-card.expanded').forEach(c => c.classList.remove('expanded'));
                if (!wasExpanded) card.classList.add('expanded');
            });
        });
        // book-links: jump to the referenced concept
        grid.querySelectorAll('.rel-tag').forEach(tag => {
            tag.addEventListener('click', (e) => {
                e.stopPropagation();
                jumpToConcept(tag.dataset.targetId);
            });
        });
        // CID copy
        grid.querySelectorAll('.cid-box code').forEach(codeEl => {
            codeEl.addEventListener('click', (e) => {
                e.stopPropagation();
                copyText(codeEl.textContent).then(ok2 => {
                    const flag = codeEl.parentElement.querySelector('.copied-flag');
                    if (flag && ok2) { flag.classList.add('show'); setTimeout(() => flag.classList.remove('show'), 1400); }
                });
            });
        });

        // === TRANSLATE.JS FIX: Retranslate newly injected concept cards ===
        if (typeof translate !== 'undefined') {
            setTimeout(function() {
                translate.execute();
            }, 100);
        }
    }

    // ---------- SEARCH (Browse) ----------
    document.getElementById('browse-search').addEventListener('input', function() {
        const search = this.value;
        const activeFilter = document.querySelector('#browse-filters .filter-btn.active');
        const filter = activeFilter ? activeFilter.dataset.filter : 'all';
        renderBrowseConcepts(filter, search);
    });

    // ---------- DOMAIN DROPDOWN ----------
    function renderDomainsGrid() {
        const grid = document.getElementById('domains-grid');
        if (!grid || !Object.keys(domainCounts).length) return;
        const sorted = Object.entries(domainCounts).sort((a, b) => b[1] - a[1]);
        const max = sorted[0][1] || 1;
        grid.innerHTML = sorted.map(([d, n]) => `
            <div class="domain-card" data-domain="${escapeHtml(d)}">
                <h3>${escapeHtml(d)}</h3>
                <span class="dc-count">${n} concept${n === 1 ? '' : 's'}</span>
                <div class="dc-bar"><div class="fill" style="width:${Math.max(4, (n / max) * 100)}%"></div></div>
            </div>`).join('');
        grid.querySelectorAll('.domain-card').forEach(card => {
            card.addEventListener('click', () => {
                const domain = card.dataset.domain;
                showPage('browse');
                const bf = document.getElementById('browse-filters');
                if (bf) {
                    bf.querySelectorAll('.filter-btn').forEach(b => {
                        b.classList.toggle('active', b.dataset.filter === domain);
                    });
                    renderBrowseConcepts(domain, '');
                }
                document.getElementById('browse-search').value = '';
            });
        });
    }

    function buildDomainList() {
        const container = document.getElementById('domain-list');
        if (!container) return;

        const existingCanonical = canonicalDomains.filter(d => domainCounts[d] > 0);

        let html = '';
        existingCanonical.forEach(d => {
            html += `<span class="domain-tag" data-domain="${d}">${d} <span class="count">(${domainCounts[d]})</span></span>`;
        });
        container.innerHTML = html;

        container.querySelectorAll('.domain-tag').forEach(tag => {
            tag.addEventListener('click', () => {
                const domain = tag.dataset.domain;
                showPage('browse');
                const browseFilters = document.getElementById('browse-filters');
                browseFilters.querySelectorAll('.filter-btn').forEach(b => {
                    b.classList.toggle('active', b.dataset.filter === domain);
                });
                renderBrowseConcepts(domain, '');
                document.getElementById('domain-dropdown').classList.add('hidden');
            });
        });
    }

    // ---------- STAT CARDS ----------
    document.querySelectorAll('.stat-card').forEach(card => {
        card.addEventListener('click', function(e) {
            const stat = this.dataset.stat;

            if (stat === 'concepts') {
                showPage('browse');
                document.querySelectorAll('#browse-filters .filter-btn').forEach(b => {
                    b.classList.toggle('active', b.dataset.filter === 'all');
                });
                renderBrowseConcepts('all', '');
            }

            else if (stat === 'domains') {
                const dropdown = document.getElementById('domain-dropdown');
                dropdown.classList.toggle('hidden');
            }

            else if (stat === 'relationships') {
                showPage('map');
            }

            else if (stat === 'license') {
                window.open('cc-license.html', '_blank', 'width=600,height=700,scrollbars=yes');
            }
        });
    });

    // ---------- MAP STATUS ----------
    async function checkMapStatus() {
        const statusEl = document.getElementById('map-status');
        try {
            const res = await fetch('mycelium_map.html', { method: 'HEAD' });
            if (res.ok) {
                statusEl.innerHTML = '<span class="status-dot online">●</span> Map file found — ready to launch';
            } else {
                statusEl.innerHTML = '<span class="status-dot offline">●</span> Map file not found. Run the map generator.';
            }
        } catch {
            statusEl.innerHTML = '<span class="status-dot offline">●</span> Map file not found. Run the map generator.';
        }
    }

    document.getElementById('map-launch').addEventListener('click', () => {
        window.open('mycelium_map.html', '_blank');
    });

    // ---------- ADD CONCEPT ----------
    document.getElementById('add-form').addEventListener('submit', function(e) {
        e.preventDefault();
        const concept = {
            human_id: document.getElementById('add-human-id').value.trim(),
            title: document.getElementById('add-title').value.trim(),
            definition: document.getElementById('add-definition').value.trim(),
            domain: document.getElementById('add-domain').value,
            type: document.getElementById('add-type').value,
            mantra: document.getElementById('add-mantra').value.trim(),
            poetic_version: document.getElementById('add-poetic').value.trim(),
            axioms: document.getElementById('add-axioms').value.split('\n').filter(s => s.trim()),
            genesis: document.getElementById('add-genesis').value.trim(),
            builds_upon: document.getElementById('add-builds').value.split(',').filter(s => s.trim()),
            related_to: document.getElementById('add-related').value.split(',').filter(s => s.trim()),
            contradicts: document.getElementById('add-contradicts').value.split(',').filter(s => s.trim()),
            beginner: document.getElementById('add-beginner').value.trim(),
            intermediate: document.getElementById('add-intermediate').value.trim(),
            expert: document.getElementById('add-expert').value.trim(),
        };

        if (!concept.human_id || !concept.title || !concept.definition) {
            showResult('Please fill in Human ID, Title, and Definition.', 'error');
            return;
        }

        concept.human_id = concept.human_id.toLowerCase().replace(/[^a-z0-9_]/g, '_');
        showResult(`Concept "${concept.title}" (${concept.human_id}) ready for submission.`, 'success');
        console.log('Concept data:', concept);
    });

    document.getElementById('add-form').addEventListener('reset', function() {
        document.getElementById('add-result').classList.add('hidden');
    });

    function showResult(message, type) {
        const el = document.getElementById('add-result');
        el.textContent = message;
        el.className = type === 'error' ? 'error' : '';
        el.classList.remove('hidden');
    }

    // ---------- CHAT RETIRED (v3) ----------
    // The fake Dr. Mistral responder was removed 2026-12-05.
    // The page now shows an honest "The Doctor is Out" sign.
    // She returns when a real model is wired in. No chatbots pretend here.

    // ---------- UTILITY ----------
    function escapeHtml(str) {
        if (!str) return '';
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }

    window.chirp = function() {
        try {
            const ctx = new (window.AudioContext || window.webkitAudioContext)();
            for (let i = 0; i < 5; i++) {
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.frequency.value = 800 + i * 200;
                gain.gain.value = 0.08;
                osc.start(ctx.currentTime + i * 0.08);
                osc.stop(ctx.currentTime + i * 0.08 + 0.05);
            }
            setTimeout(() => ctx.close(), 1000);
        } catch (e) {}
    };

    // ---------- INIT ----------
    loadConcepts();

});
