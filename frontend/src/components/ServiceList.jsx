function ServiceList({ services, onDeleteService, onEditService }) {
  return (
    <section className="card">
      <div className="list-heading">
        <div>
          <span className="card-kicker">Catalogo</span>
          <h2>Servicos cadastrados</h2>
        </div>
        <span className="count-badge">{services.length}</span>
      </div>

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

              <div className="item-actions">
                <button
                  type="button"
                  className="edit-button"
                  onClick={() => onEditService(service)}
                >
                  Editar
                </button>
                <button
                  type="button"
                  className="delete-button"
                  onClick={() => onDeleteService(service.service_id)}
                >
                  Excluir
                </button>
              </div>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export default ServiceList;
