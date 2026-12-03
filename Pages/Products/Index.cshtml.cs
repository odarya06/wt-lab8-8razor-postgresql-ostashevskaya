using wt_lab8_8razor_postgresql_ostashevskaya.Data;
using wt_lab8_8razor_postgresql_ostashevskaya.Models;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.RazorPages;
using Microsoft.EntityFrameworkCore;

namespace wt_lab8_8razor_postgresql_ostashevskaya.Pages.Products;

public class IndexModel : PageModel
{
    private readonly AppDbContext _context;

    public IndexModel(AppDbContext context)
    {
        _context = context;
    }

    public List<Product> Products { get; private set; } = new();

    public decimal TotalValue { get; private set; }

    [BindProperty(SupportsGet = true)]
    public string? Search { get; set; }

    public async Task OnGetAsync()
    {
        var query = _context.Products.AsNoTracking().AsQueryable();

        if (!string.IsNullOrWhiteSpace(Search))
        {
            var pattern = Search.Trim();
            query = query.Where(product =>
                EF.Functions.ILike(product.Name, $"%{pattern}%") ||
                EF.Functions.ILike(product.Sku, $"%{pattern}%"));
        }

        Products = await query
            .OrderBy(product => product.Name)
            .ToListAsync();

        TotalValue = Products.Sum(product => product.TotalValue);
    }
}
