/** Se vuelve a montar al cambiar de sección: anima la entrada de cada página. */
export default function Plantilla({ children }: { children: React.ReactNode }) {
  return <div className="pagina">{children}</div>;
}
