@Component
public class RequestIdFilter extends OncePerRequestFilter {

    @Override
    protected void doFilterInternal(
            HttpServletRequest request,
            HttpServletResponse response,
            FilterChain filterChain) {

        String requestId = UUID.randomUUID().toString();

        filterChain.doFilter(request, response);
    }
}
