using System.Globalization;
using Microsoft.AspNetCore.HttpOverrides;
using Microsoft.EntityFrameworkCore;
using wt_lab8_8razor_postgresql_ostashevskaya.Data;
using wt_lab8_8razor_postgresql_ostashevskaya.Infrastructure;

// Npgsql 8 по умолчанию требует DateTime в UTC. Модель WT-5 использует
// DateTime.Today (локальная дата), поэтому включаем совместимый режим.
AppContext.SetSwitch("Npgsql.EnableLegacyTimestampBehavior", true);

// Единая культура для форматирования цен и дат в интерфейсе.
var culture = new CultureInfo("ru-RU");
CultureInfo.DefaultThreadCurrentCulture = culture;
CultureInfo.DefaultThreadCurrentUICulture = culture;

var builder = WebApplication.CreateBuilder(args);

// Строка подключения: локально — ConnectionStrings:DefaultConnection,
// на Render — переменная окружения DATABASE_URL.
var connectionString = builder.Configuration.GetConnectionString("DefaultConnection");
var databaseUrl = builder.Configuration["DATABASE_URL"];

if (!string.IsNullOrWhiteSpace(databaseUrl))
{
    var uri = new Uri(databaseUrl);
    var userInfo = uri.UserInfo.Split(':', 2);
    var databasePort = uri.Port > 0 ? uri.Port : 5432;

    connectionString =
        $"Host={uri.Host};" +
        $"Port={databasePort};" +
        $"Database={uri.AbsolutePath.TrimStart('/')};" +
        $"Username={Uri.UnescapeDataString(userInfo[0])};" +
        $"Password={Uri.UnescapeDataString(userInfo[1])};" +
        "SSL Mode=Prefer;Trust Server Certificate=true";
}

if (string.IsNullOrWhiteSpace(connectionString))
{
    throw new InvalidOperationException(
        "Не задана строка подключения: ConnectionStrings:DefaultConnection или DATABASE_URL.");
}

// Razor Pages + нестандартный связыватель decimal,
// который принимает цену и с точкой, и с запятой.
builder.Services
    .AddRazorPages()
    .AddMvcOptions(options => options.ModelBinderProviders.Insert(0, new InvariantDecimalModelBinderProvider()));

// Подключение Entity Framework Core к PostgreSQL.
builder.Services.AddDbContext<AppDbContext>(options =>
    options.UseNpgsql(connectionString));

// Render передаёт порт через переменную окружения PORT.
// По умолчанию используется 10000 — стандартный порт Web Service на Render.
var port = Environment.GetEnvironmentVariable("PORT") ?? "10000";
builder.WebHost.UseUrls($"http://0.0.0.0:{port}");

var app = builder.Build();

// Для учебного проекта миграции применяются при запуске приложения.
// В рабочем проекте миграции обычно выполняют отдельным шагом деплоя.
using (var scope = app.Services.CreateScope())
{
    var db = scope.ServiceProvider.GetRequiredService<AppDbContext>();
    db.Database.Migrate();
}

if (!app.Environment.IsDevelopment())
{
    app.UseExceptionHandler("/Error");
    app.UseHsts();
}

// Render завершает HTTPS на балансировщике и передаёт запрос по HTTP.
app.UseForwardedHeaders(new ForwardedHeadersOptions
{
    ForwardedHeaders = ForwardedHeaders.XForwardedFor | ForwardedHeaders.XForwardedProto
});

app.UseStaticFiles();
app.UseRouting();
app.UseAuthorization();
app.MapRazorPages();

app.Run();
