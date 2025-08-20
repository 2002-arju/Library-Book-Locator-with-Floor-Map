const resultsEl = document.getElementById('results');
const searchForm = document.getElementById('search-form');
const searchInput = document.getElementById('search-input');
const filterFloor = document.getElementById('filter-floor');

const pillsBar = document.createElement('div');
pillsBar.className = 'pills';
searchForm?.after(pillsBar);

function getCurrentUser(){
	try{ const v = localStorage.getItem('currentUser'); return v? JSON.parse(v): null; }catch{return null}
}
async function ensureUser(){
	let u = getCurrentUser();
	if(u) return u;
	const name = prompt('Enter your name to borrow:');
	const email = prompt('Enter your email:');
	if(!name || !email) return null;
	const res = await fetch('/api/users', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({name, email}) });
	const data = await res.json();
	localStorage.setItem('currentUser', JSON.stringify(data));
	return data;
}

async function loadGenres(){
	const res = await fetch('/api/books?q=');
	const data = await res.json();
	const genres = [...new Set((data.items||[]).map(b=>b.genre).filter(Boolean))];
	pillsBar.innerHTML = '';
	for(const g of genres){
		const pill = document.createElement('button');
		pill.type='button';
		pill.className='pill';
		pill.textContent = g;
		pill.addEventListener('click',()=>{
			const active = pill.classList.toggle('pill--active');
			[...pillsBar.querySelectorAll('.pill')].forEach(el=>{ if(el!==pill) el.classList.remove('pill--active'); });
			doSearch();
		});
		pillsBar.appendChild(pill);
	}
}

function renderResults(items){
	resultsEl.innerHTML = '';
	if(!items.length){
		resultsEl.innerHTML = '<li class="list__item">No results found.</li>';
		return;
	}
	for(const b of items){
		const li = document.createElement('li');
		li.className = 'list__item';
		li.innerHTML = `
			<strong>${b.title}</strong> <span class="meta">by ${b.author}</span>
			<div class="meta">Genre: ${b.genre || '—'} · Floor: ${b.floor} · Shelf: ${b.shelf_id ?? '—'} · ${b.is_available ? 'Available' : 'Borrowed'}</div>
			<div style="margin-top:8px;display:flex;gap:8px;flex-wrap:wrap">
				<button class="btn btn--small" data-action="locate" data-id="${b.id}" data-floor="${b.floor}">Show on Map</button>
				${b.is_available ? `<button class="btn btn--small" data-action="borrow" data-id="${b.id}">Borrow</button>` : `<button class="btn btn--small btn--secondary" data-action="return" data-id="${b.id}">Return</button>`}
			</div>
		`;
		resultsEl.appendChild(li);
	}
}

function getActiveGenre(){
	const active = pillsBar.querySelector('.pill--active');
	return active?.textContent || '';
}

async function doSearch(ev){
	if(ev) ev.preventDefault();
	const params = new URLSearchParams();
	if(searchInput.value) params.set('q', searchInput.value);
	if(filterFloor.value) params.set('floor', filterFloor.value);
	const g = getActiveGenre();
	if(g) params.set('genre', g);
	const res = await fetch(`/api/books?${params.toString()}`);
	const data = await res.json();
	renderResults(data.items || []);
}

resultsEl?.addEventListener('click', async (e)=>{
	const btn = e.target.closest('button');
	if(!btn) return;
	const action = btn.getAttribute('data-action');
	if(action === 'locate'){
		const id = btn.getAttribute('data-id');
		const floor = parseInt(btn.getAttribute('data-floor'), 10);
		const selector = document.getElementById('floor-select');
		const res = await fetch(`/api/books/${id}`);
		const detail = await res.json();
		let x, y;
		if(detail.shelf && typeof detail.shelf.pos_x === 'number' && typeof detail.shelf.pos_y === 'number'){
			x = detail.shelf.pos_x; y = detail.shelf.pos_y;
		}else{
			x = (detail.id * 13) % 90 + 5; y = (detail.id * 7) % 90 + 5;
		}
		if(selector){
			const currentFloor = parseInt(selector.value, 10);
			if(currentFloor !== floor){
				await window.MapAPI?.routeAcrossFloors(floor, {x,y});
				return;
			}
		}
		await window.MapAPI?.loadFloorSvg(String(floor));
		setTimeout(()=> {
			window.MapAPI?.highlightLocation({x,y});
			window.MapAPI?.routeTo({x,y});
		}, 200);
	}
	if(action === 'borrow'){
		const user = await ensureUser();
		if(!user){ alert('User info required'); return; }
		const id = btn.getAttribute('data-id');
		const res = await fetch(`/api/books/${id}/borrow`, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ user_id: user.id }) });
		if(res.ok){ btn.textContent='Borrowed'; btn.disabled=true; }
	}
	if(action === 'return'){
		const id = btn.getAttribute('data-id');
		const res = await fetch(`/api/books/${id}/return`, { method:'POST' });
		if(res.ok){ btn.textContent='Returned'; btn.disabled=true; }
	}
});

searchForm?.addEventListener('submit', doSearch);
if(searchInput){
	searchInput.addEventListener('input', ()=>{
		if(searchInput.value.length >= 2){
			doSearch();
		}
	});
}

if(searchInput?.value){
	doSearch();
}
loadGenres();
