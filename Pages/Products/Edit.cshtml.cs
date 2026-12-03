using wt_lab8_8razor_postgresql_ostashevskaya.Data;
using wt_lab8_8razor_postgresql_ostashevskaya.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.RazorPages;
using Microsoft.EntityFrameworkCore;

namespace wt_lab8_8razor_postgresql_ostashevskaya.Pages.Products;

public class EditModel : PageModel
{
    private readonly AppDbContext _context;

    public EditModel(AppDbContext context)
    {
        _context = context;
    }

    [BindProperty]
    public Product Product { get; set; } = new();

    public async Task<IActionResult> OnGetAsync(int id)
    {
        var product = await _context.Products.FindAsync(id);
        if (product is null)
        {
            return NotFound();
        }

        Product = product;
        return Page();
    }

    public async Task<IActionResult> OnPostAsync(int id)
    {
        if (await _context.Products.AnyAsync(item =>
                item.Sku == Product.Sku && item.Id != id))
        {
            ModelState.AddModelError("Product.Sku", "Товар с таким артикулом уже существует");
        }

        if (!ModelState.IsValid)
        {
            return Page();
        }

        var existing = await _context.Products.FindAsync(id);
        if (existing is null)
        {
            return NotFound();
        }

        existing.Name = Product.Name;
        existing.Sku = Product.Sku;
        existing.Category = Product.Category;
        existing.Supplier = Product.Supplier;
        existing.Quantity = Product.Quantity;
        existing.Price = Product.Price;
        existing.Description = Product.Description;
        existing.IsAvailable = Product.IsAvailable;
        existing.ReceivedAt = Product.ReceivedAt;

        await _context.SaveChangesAsync();

        TempData["Success"] = $"Изменения товара «{existing.Name}» сохранены.";
        return RedirectToPage("./Details", new { id });
    }
}
