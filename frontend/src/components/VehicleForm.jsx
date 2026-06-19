function VehicleForm({
  vehicleForm,
  users,
  vehicleMessage,
  isEditing,
  onChange,
  onSubmit,
}) {
  return (
    <section className="card">
      <div className="card-heading">
        <span className="card-kicker">
          {isEditing ? "Atualizacao" : "Novo veiculo"}
        </span>
        <h2>{isEditing ? "Editar veiculo" : "Cadastrar veiculo"}</h2>
        <p>Vincule o veiculo ao cliente responsavel.</p>
      </div>

      <form onSubmit={onSubmit} className="form">
        <select
          name="user_id"
          value={vehicleForm.user_id}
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

        <input
          name="plate"
          placeholder="Placa"
          value={vehicleForm.plate}
          onChange={onChange}
          required
          disabled={isEditing}
        />

        <input
          name="model"
          placeholder="Modelo"
          value={vehicleForm.model}
          onChange={onChange}
          required
        />

        <input
          name="color"
          placeholder="Cor"
          value={vehicleForm.color}
          onChange={onChange}
          required
        />

        <button type="submit">
          {isEditing ? "Salvar veiculo" : "Cadastrar veiculo"}
        </button>
      </form>

      {vehicleMessage && <p className="message">{vehicleMessage}</p>}
    </section>
  );
}

export default VehicleForm;
