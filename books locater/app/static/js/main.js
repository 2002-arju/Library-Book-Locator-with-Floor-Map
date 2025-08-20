document.addEventListener('DOMContentLoaded',()=>{
	// Smooth anchor links
	document.querySelectorAll('a[href^="#"]').forEach(a=>{
		a.addEventListener('click',e=>{
			const id=a.getAttribute('href');
			if(id.length>1){
				e.preventDefault();
				document.querySelector(id)?.scrollIntoView({behavior:'smooth'});
			}
		});
	});

	// Theme toggle
	const root = document.documentElement;
	const saved = localStorage.getItem('theme');
	if(saved){
		root.setAttribute('data-theme', saved);
		const btn = document.getElementById('theme-toggle');
		if(btn) btn.textContent = saved === 'light' ? '🌙' : '☀️';
	}
	document.getElementById('theme-toggle')?.addEventListener('click',()=>{
		const isLight = root.getAttribute('data-theme') === 'light';
		const next = isLight ? '' : 'light';
		if(next){ root.setAttribute('data-theme', next); } else { root.removeAttribute('data-theme'); }
		localStorage.setItem('theme', next);
		const btn = document.getElementById('theme-toggle');
		if(btn) btn.textContent = next === 'light' ? '🌙' : '☀️';
	});
});
