function OrderForm({
  orderForm,
  users,
  vehicles,
  services,
  orderMessage,
  onChange,
  onServiceToggle,
  onSubmit,
}) {
  const filteredVehicles = vehicles.filter(
    (vehicle) => vehicle.owner_user_id === orderForm.user_id
  );

  return (
    <section className="card">
      <div className="card-heading">
        <span className="card-kicker">Novo atendimento</span>
        <h2>Criar ordem de servico</h2>
        <p>Selecione cliente, veiculo e servicos desejados.</p>
      </div>

      <form onSubmit={onSubmit} className="form">
        <select
          name="user_id"
          value={orderForm.user_id}
          onChange={onChange}
          required
        >
          <option value="">Selecione um usuario</option>

          {users.map((user) => (
            <option key={user.user_id} value={user.user_id}>
              {user.name}
            </option>
          ))}
        </select>

        <select
          name="vehicle_plate"
          value={orderForm.vehicle_plate}
          onChange={onChange}
          required
          disabled={!orderForm.user_id}
        >
          <option value="">
            {orderForm.user_id
              ? "Selecione um veiculo"
              : "Selecione um usuario primeiro"}
          </option>

          {filteredVehicles.map((vehicle, index) => (
            <option key={vehicle.plate || index} value={vehicle.plate}>
              {vehicle.model} - {vehicle.plate}
            </option>
          ))}
        </select>

        <div className="checkbox-group">
          <strong>Servicos</strong>

          {services.map((service) => (
            <label key={service.service_id} className="checkbox-item">
              <input
                type="checkbox"
                checked={orderForm.service_ids.includes(service.service_id)}
                onChange={() => onServiceToggle(service.service_id)}
              />
              {service.name} - R$ {Number(service.price_brl).toFixed(2)}
            </label>
          ))}
        </div>

        <button type="submit">Criar ordem</button>
      </form>

      {orderMessage && <p className="message">{orderMessage}</p>}
    </section>
  );
}

export default OrderForm;
