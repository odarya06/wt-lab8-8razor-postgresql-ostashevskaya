using Microsoft.EntityFrameworkCore;
using wt_lab8_8razor_postgresql_ostashevskaya.Models;

namespace wt_lab8_8razor_postgresql_ostashevskaya.Data;

/// <summary>
/// Контекст базы данных приложения. Обеспечивает доступ к таблице Products
/// через Entity Framework Core и провайдер Npgsql.
/// </summary>
public class AppDbContext : DbContext
{
    public AppDbContext(DbContextOptions<AppDbContext> options)
        : base(options)
    {
    }

    public DbSet<Product> Products => Set<Product>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Product>(entity =>
        {
            entity.ToTable("Products");
            entity.HasKey(product => product.Id);

            entity.Property(product => product.Price).HasPrecision(12, 2);
            entity.Property(product => product.Description).HasMaxLength(300);

            // Артикул товара должен быть уникальным.
            entity.HasIndex(product => product.Sku).IsUnique();

            // Начальные данные перенесены из ProductStore лабораторной работы WT-5.
            entity.HasData(
                new Product
                {
                    Id = 1,
                    Name = "Ноутбук Lenovo ThinkPad E14",
                    Sku = "SKU-1001",
                    Category = "Компьютеры",
                    Supplier = "ООО «ТехноСнаб»",
                    Quantity = 12,
                    Price = 2_899m,
                    IsAvailable = true,
                    ReceivedAt = new DateTime(2026, 11, 28, 0, 0, 0, DateTimeKind.Utc)
                },
                new Product
                {
                    Id = 2,
                    Name = "Беспроводная мышь Logitech M185",
                    Sku = "SKU-1002",
                    Category = "Аксессуары",
                    Supplier = "ООО «ТехноСнаб»",
                    Quantity = 48,
                    Price = 79m,
                    IsAvailable = true,
                    ReceivedAt = new DateTime(2026, 11, 26, 0, 0, 0, DateTimeKind.Utc)
                },
                new Product
                {
                    Id = 3,
                    Name = "Офисное кресло ErgoLine Comfort",
                    Sku = "SKU-2001",
                    Category = "Мебель",
                    Supplier = "Мебельная фабрика «Комфорт»",
                    Quantity = 7,
                    Price = 529m,
                    IsAvailable = true,
                    ReceivedAt = new DateTime(2026, 11, 21, 0, 0, 0, DateTimeKind.Utc)
                },
                new Product
                {
                    Id = 4,
                    Name = "Монитор Dell UltraSharp 27″",
                    Sku = "SKU-1003",
                    Category = "Компьютеры",
                    Supplier = "ООО «ТехноСнаб»",
                    Quantity = 0,
                    Price = 1_099m,
                    IsAvailable = false,
                    ReceivedAt = new DateTime(2026, 11, 17, 0, 0, 0, DateTimeKind.Utc)
                },
                new Product
                {
                    Id = 5,
                    Name = "Бумага офисная А4, 500 листов",
                    Sku = "SKU-3001",
                    Category = "Расходники",
                    Supplier = "ООО «Офис-Маркет»",
                    Quantity = 120,
                    Price = 12.90m,
                    IsAvailable = true,
                    ReceivedAt = new DateTime(2026, 11, 30, 0, 0, 0, DateTimeKind.Utc)
                },
                new Product
                {
                    Id = 6,
                    Name = "Стеллаж складской металлический",
                    Sku = "SKU-2002",
                    Category = "Мебель",
                    Supplier = "Мебельная фабрика «Комфорт»",
                    Quantity = 15,
                    Price = 249m,
                    IsAvailable = true,
                    ReceivedAt = new DateTime(2026, 11, 11, 0, 0, 0, DateTimeKind.Utc)
                });
        });
    }
}
