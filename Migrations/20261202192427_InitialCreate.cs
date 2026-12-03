using System;
using Microsoft.EntityFrameworkCore.Migrations;
using Npgsql.EntityFrameworkCore.PostgreSQL.Metadata;

#nullable disable

#pragma warning disable CA1814 // Prefer jagged arrays over multidimensional

namespace wt_lab8_8razor_postgresql_ostashevskaya.Migrations
{
    /// <inheritdoc />
    public partial class InitialCreate : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "Products",
                columns: table => new
                {
                    Id = table.Column<int>(type: "integer", nullable: false)
                        .Annotation("Npgsql:ValueGenerationStrategy", NpgsqlValueGenerationStrategy.IdentityByDefaultColumn),
                    Name = table.Column<string>(type: "character varying(100)", maxLength: 100, nullable: false),
                    Sku = table.Column<string>(type: "character varying(20)", maxLength: 20, nullable: false),
                    Category = table.Column<string>(type: "character varying(50)", maxLength: 50, nullable: false),
                    Supplier = table.Column<string>(type: "character varying(100)", maxLength: 100, nullable: false),
                    Quantity = table.Column<int>(type: "integer", nullable: false),
                    Price = table.Column<decimal>(type: "numeric(12,2)", precision: 12, scale: 2, nullable: false),
                    IsAvailable = table.Column<bool>(type: "boolean", nullable: false),
                    ReceivedAt = table.Column<DateTime>(type: "timestamp without time zone", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_Products", x => x.Id);
                });

            migrationBuilder.InsertData(
                table: "Products",
                columns: new[] { "Id", "Category", "IsAvailable", "Name", "Price", "Quantity", "ReceivedAt", "Sku", "Supplier" },
                values: new object[,]
                {
                    { 1, "Компьютеры", true, "Ноутбук Lenovo ThinkPad E14", 2899m, 12, new DateTime(2026, 11, 28, 0, 0, 0, 0, DateTimeKind.Utc), "SKU-1001", "ООО «ТехноСнаб»" },
                    { 2, "Аксессуары", true, "Беспроводная мышь Logitech M185", 79m, 48, new DateTime(2026, 11, 26, 0, 0, 0, 0, DateTimeKind.Utc), "SKU-1002", "ООО «ТехноСнаб»" },
                    { 3, "Мебель", true, "Офисное кресло ErgoLine Comfort", 529m, 7, new DateTime(2026, 11, 21, 0, 0, 0, 0, DateTimeKind.Utc), "SKU-2001", "Мебельная фабрика «Комфорт»" },
                    { 4, "Компьютеры", false, "Монитор Dell UltraSharp 27″", 1099m, 0, new DateTime(2026, 11, 17, 0, 0, 0, 0, DateTimeKind.Utc), "SKU-1003", "ООО «ТехноСнаб»" },
                    { 5, "Расходники", true, "Бумага офисная А4, 500 листов", 12.90m, 120, new DateTime(2026, 11, 30, 0, 0, 0, 0, DateTimeKind.Utc), "SKU-3001", "ООО «Офис-Маркет»" },
                    { 6, "Мебель", true, "Стеллаж складской металлический", 249m, 15, new DateTime(2026, 11, 11, 0, 0, 0, 0, DateTimeKind.Utc), "SKU-2002", "Мебельная фабрика «Комфорт»" }
                });

            migrationBuilder.CreateIndex(
                name: "IX_Products_Sku",
                table: "Products",
                column: "Sku",
                unique: true);
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "Products");
        }
    }
}
