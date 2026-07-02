function UserForm({ form, message, isSubmitting, onChange, onSubmit }) {
  return (
    <section className="card">
      <div className="card-heading">
        <h2>Cadastrar usuario</h2>
      </div>

      <form onSubmit={onSubmit} className="form">
        <input
          name="name"
          placeholder="Nome"
          value={form.name}
          onChange={onChange}
          required
        />

        <input
          name="birth_date"
          placeholder="Data de nascimento"
          value={form.birth_date}
          onChange={onChange}
          required
        />

        <input
          name="email"
          placeholder="E-mail"
          value={form.email}
          onChange={onChange}
          required
        />

        <input
          name="cpf"
          placeholder="CPF"
          value={form.cpf}
          onChange={onChange}
          required
        />

        <button type="submit" disabled={isSubmitting}>
          {isSubmitting ? "Salvando..." : "Cadastrar"}
        </button>
      </form>

      {message && <p className="message">{message}</p>}
    </section>
  );
}

export default UserForm;
