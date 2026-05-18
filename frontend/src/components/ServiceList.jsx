function ServiceList({ services, onDeleteService, onEditService }) {
  return (
    <section className="card">
      <h2>Servicos cadastrados</h2>

      {services.length === 0 ? (
        <p>Nenhum servico encontrado.</p>
      ) : (
        <ul className="user-list">
          {services.map((service) => (
            <li key={service.service_id} className="user-item">
              <div>
                <strong>{service.name}</strong>
                <span>R$ {Number(service.price_brl).toFixed(2)}</span>
              </div>

              <button
                className="edit-button"
                onClick={() => onEditService(service)}
              >
                Editar
              </button>

              <button
                className="delete-button"
                onClick={() => onDeleteService(service.service_id)}
              >
                Excluir
              </button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export default ServiceList;
