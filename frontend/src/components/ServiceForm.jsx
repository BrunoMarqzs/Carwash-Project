function ServiceForm({
  serviceForm,
  serviceMessage,
  isEditing,
  onChange,
  onSubmit,
}) {
  return (
    <section className="card">
      <div className="card-heading">
        <span className="card-kicker">
          {isEditing ? "Atualizacao" : "Novo servico"}
        </span>
        <h2>{isEditing ? "Editar servico" : "Cadastrar servico"}</h2>
        <p>Defina o nome e o valor cobrado pelo atendimento.</p>
      </div>

      <form onSubmit={onSubmit} className="form">
        <input
          name="name"
          placeholder="Nome do servico"
          value={serviceForm.name}
          onChange={onChange}
          required
        />

        <input
          name="price_brl"
          type="number"
          step="0.01"
          placeholder="Preco"
          value={serviceForm.price_brl}
          onChange={onChange}
          required
        />

        <button type="submit">
          {isEditing ? "Salvar servico" : "Cadastrar servico"}
        </button>
      </form>

      {serviceMessage && <p className="message">{serviceMessage}</p>}
    </section>
  );
}

export default ServiceForm;
