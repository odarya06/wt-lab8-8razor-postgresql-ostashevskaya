using wt_lab8_8razor_postgresql_ostashevskaya.Data;
using wt_lab8_8razor_postgresql_ostashevskaya.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.RazorPages;
using Microsoft.EntityFrameworkCore;

namespace wt_lab8_8razor_postgresql_ostashevskaya.Pages.Products;

public class CreateModel : PageModel
{
    private readonly AppDbContext _context;

    public CreateModel(AppDbContext context)
    {
        _context = context;
    }

    [BindProperty]
    public Product Product { get; set; } = new()
    {
        ReceivedAt = DateTime.Today,
        IsAvailable = true
    };

    public void OnGet()
    {
    }

    public async Task<IActionResult> OnPostAsync()
    {
        if (await _context.Products.AnyAsync(item => item.Sku == Product.Sku))
        {
            ModelState.AddModelError("Product.Sku", "Товар с таким артикулом уже существует");
        }

        if (!ModelState.IsValid)
        {
            return Page();
        }

        _context.Products.Add(Product);
        await _context.SaveChangesAsync();

        TempData["Success"] = $"Товар «{Product.Name}» добавлен в каталог.";
        return RedirectToPage("./Index");
    }
}
