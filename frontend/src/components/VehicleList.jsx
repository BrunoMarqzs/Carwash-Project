function VehicleList({ vehicles, onEditVehicle, onDeleteVehicle }) {
  return (
    <section className="card">
      <div className="list-heading">
        <div>
          <span className="card-kicker">Frota atendida</span>
          <h2>Veiculos cadastrados</h2>
        </div>
        <span className="count-badge">{vehicles.length}</span>
      </div>

      {vehicles.length === 0 ? (
        <p>Nenhum veiculo encontrado.</p>
      ) : (
        <ul className="user-list">
          {vehicles.map((vehicle, index) => (
            <li
              key={vehicle.vehicle_id || vehicle.plate || index}
              className="user-item"
            >
              <div>
                <strong>{vehicle.model}</strong>
                <span>Placa: {vehicle.plate}</span>
                <span>Cor: {vehicle.color}</span>
              </div>

              <div className="item-actions">
                <button
                  type="button"
                  className="edit-button"
                  onClick={() => onEditVehicle(vehicle)}
                >
                  Editar
                </button>
                <button
                  type="button"
                  className="delete-button"
                  onClick={() => onDeleteVehicle(vehicle.plate)}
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

export default VehicleList;
