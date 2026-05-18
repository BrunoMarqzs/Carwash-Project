function VehicleList({ vehicles, onEditVehicle, onDeleteVehicle }) {
  return (
    <section className="card">
      <h2>Veiculos cadastrados</h2>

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

              <button
                className="edit-button"
                onClick={() => onEditVehicle(vehicle)}
              >
                Editar
              </button>

              <button
                className="delete-button"
                onClick={() => onDeleteVehicle(vehicle.plate)}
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

export default VehicleList;
