"""CSS original das paginas OLX Pay (usado pelos templates)."""
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@500;700;800;900&display=swap');
* { box-sizing: border-box; }
body { margin: 0; font-family: 'Poppins', Arial, Helvetica, sans-serif; background: #f4f4f4; color: #222; }

/* Cabeçalho roxo com OLX e OLX Pay */
.topo {
  background: #6A32AD;
  max-width: 720px;
  margin: 0 auto;
  padding: 14px 18px;
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 14px;
  border-bottom: 0;
}
.logo {
  background: #fff;
  color: #6A32AD;
  padding: 6px 12px;
  border-radius: 8px;
  font-family: 'Poppins', Arial, sans-serif;
  font-size: 24px;
  font-weight: 900;
  letter-spacing: -1px;
  text-transform: uppercase;
  line-height: 1;
}
.selo {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding-left: 14px;
  border-left: 1px solid rgba(255, 255, 255, .45);
  color: #fff;
  font-size: 0;
  font-weight: 700;
  white-space: nowrap;
}
.selo::before {
  content: "";
  width: 22px;
  height: 16px;
  flex: 0 0 auto;
  border: 2px solid #d8b4fe;
  border-radius: 4px;
  box-shadow: inset 0 4px 0 #d8b4fe;
}
.selo::after {
  content: "OLX Pay";
  font-size: 20px;
  font-weight: 800;
  line-height: 1;
}

.wrap { max-width: 720px; margin: 0 auto; padding: 18px 14px 40px; }
.verde { background: #dff3e4; color: #1d7a45; padding: 12px 14px; border-radius: 10px; font-weight: 700; margin-bottom: 14px; }
.card { background: #fff; border: 1px solid #e5e5e5; border-radius: 12px; padding: 16px; margin-bottom: 14px; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
@media (max-width: 600px) { .grid2 { grid-template-columns: 1fr; } }
.titulo { font-size: 18px; font-weight: 700; margin-bottom: 6px; }
.preco { color: #6A32AD; font-size: 24px; font-weight: 900; }
.rotulo { font-size: 11px; color: #999; font-weight: 700; letter-spacing: 1px; margin-bottom: 6px; }
.linha { display: flex; justify-content: space-between; gap: 12px; padding: 8px 0; border-bottom: 1px solid #f0f0f0; font-size: 14px; }
.linha:last-child { border-bottom: 0; }
.btn { display: block; text-align: center; background: #6A32AD; color: #fff; text-decoration: none; font-weight: 700; padding: 15px; border-radius: 10px; border: 0; cursor: pointer; font-size: 16px; width: 100%; margin-top: 6px; }
.btn:hover { background: #57248f; }
.foto-produto { width: 100%; max-height: 420px; object-fit: cover; border-radius: 12px; margin-bottom: 14px; display: block; background: #ddd; }
.fotos { display: grid; grid-template-columns: repeat(auto-fill, minmax(120px, 1fr)); gap: 8px; margin-bottom: 14px; }
.fotos img { width: 100%; height: 110px; object-fit: cover; border-radius: 8px; background: #ddd; }
.qr { max-width: 280px; width: 100%; }
.pix-code { word-break: break-all; font-family: monospace; font-size: 12px; background: #f6f6f6; padding: 10px; border-radius: 8px; margin: 12px 0; }
.taxa-card { text-align: center; }
label { display: block; font-size: 14px; font-weight: 700; margin-bottom: 12px; }
label input { width: 100%; margin-top: 5px; padding: 11px; border: 1px solid #ccc; border-radius: 8px; font-size: 15px; }
"""