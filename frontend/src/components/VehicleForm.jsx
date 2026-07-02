function VehicleForm({
  vehicleForm,
  users,
  vehicleMessage,
  isEditing,
  isSubmitting,
  onChange,
  onSubmit,
}) {
  return (
    <section className="card">
      <div className="card-heading">
        <h2>{isEditing ? "Editar veiculo" : "Cadastrar veiculo"}</h2>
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

        <button type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Salvando..." : isEditing ? "Salvar" : "Cadastrar"}
        </button>
      </form>

      {vehicleMessage && <p className="message">{vehicleMessage}</p>}
    </section>
  );
}

export default VehicleForm;
